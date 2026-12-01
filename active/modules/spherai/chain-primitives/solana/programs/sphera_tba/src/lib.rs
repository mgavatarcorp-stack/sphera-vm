#![allow(unexpected_cfgs)]

use anchor_lang::{
    prelude::*,
    solana_program::{
        instruction::{AccountMeta, Instruction},
        program::invoke_signed,
    },
};
use anchor_spl::token_interface::{Mint, TokenAccount, TokenInterface};

declare_id!("Fg6PaFpoGXkYsidMpWxqSWY6W2BeZ7FEfcYkgMQhg7KD");

const ACCOUNT_SEED: &[u8] = b"sphera-tba";
const VAULT_SEED: &[u8] = b"sphera-vault";

#[program]
pub mod sphera_tba {
    use super::*;

    pub fn initialize(ctx: Context<Initialize>, salt: [u8; 32]) -> Result<()> {
        assert_controller(
            &ctx.accounts.mint,
            &ctx.accounts.controller_token,
            &ctx.accounts.controller,
            &ctx.accounts.token_program,
        )?;

        let account = &mut ctx.accounts.account;
        account.version = 1;
        account.mint = ctx.accounts.mint.key();
        account.token_program = ctx.accounts.token_program.key();
        account.salt = salt;
        account.account_bump = ctx.bumps.account;
        account.vault_bump = ctx.bumps.vault;
        account.state = 0;
        Ok(())
    }

    /// Invoke another Solana program with the vault PDA as a signer.
    ///
    /// Remaining accounts preserve their transaction privileges. The vault must also appear in
    /// the remaining-account list at the position expected by the target instruction; only that
    /// account is promoted to a PDA signer.
    pub fn execute<'info>(
        ctx: Context<'_, '_, '_, 'info, Execute<'info>>,
        data: Vec<u8>,
    ) -> Result<()> {
        assert_controller(
            &ctx.accounts.mint,
            &ctx.accounts.controller_token,
            &ctx.accounts.controller,
            &ctx.accounts.token_program,
        )?;
        require_keys_neq!(
            ctx.accounts.target_program.key(),
            crate::ID,
            SpheraError::RecursiveInvocation
        );

        let vault_key = ctx.accounts.vault.key();
        let mut saw_vault = false;
        let metas = ctx
            .remaining_accounts
            .iter()
            .map(|info| {
                let is_vault = info.key() == vault_key;
                saw_vault |= is_vault;
                let is_signer = info.is_signer || is_vault;
                if info.is_writable {
                    AccountMeta::new(info.key(), is_signer)
                } else {
                    AccountMeta::new_readonly(info.key(), is_signer)
                }
            })
            .collect::<Vec<_>>();
        require!(saw_vault, SpheraError::VaultMissingFromCpi);

        let instruction = Instruction {
            program_id: ctx.accounts.target_program.key(),
            accounts: metas,
            data,
        };
        let mut account_infos = ctx.remaining_accounts.to_vec();
        account_infos.push(ctx.accounts.target_program.to_account_info());

        let account_key = ctx.accounts.account.key();
        let bump = [ctx.accounts.account.vault_bump];
        let signer_seeds: &[&[u8]] = &[VAULT_SEED, account_key.as_ref(), &bump];
        invoke_signed(&instruction, &account_infos, &[signer_seeds])?;

        ctx.accounts.account.state = ctx
            .accounts
            .account
            .state
            .checked_add(1)
            .ok_or(SpheraError::StateOverflow)?;
        Ok(())
    }
}

#[derive(Accounts)]
#[instruction(salt: [u8; 32])]
pub struct Initialize<'info> {
    #[account(
        init,
        payer = payer,
        space = 8 + BoundAccount::INIT_SPACE,
        seeds = [ACCOUNT_SEED, mint.key().as_ref(), salt.as_ref()],
        bump
    )]
    pub account: Account<'info, BoundAccount>,
    /// CHECK: This PDA owns assets and signs CPIs; it intentionally stores no data.
    #[account(seeds = [VAULT_SEED, account.key().as_ref()], bump)]
    pub vault: UncheckedAccount<'info>,
    pub mint: InterfaceAccount<'info, Mint>,
    pub controller_token: InterfaceAccount<'info, TokenAccount>,
    pub controller: Signer<'info>,
    #[account(mut)]
    pub payer: Signer<'info>,
    pub token_program: Interface<'info, TokenInterface>,
    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct Execute<'info> {
    #[account(
        mut,
        seeds = [ACCOUNT_SEED, mint.key().as_ref(), account.salt.as_ref()],
        bump = account.account_bump,
        has_one = mint,
        constraint = account.token_program == token_program.key() @ SpheraError::WrongTokenProgram
    )]
    pub account: Account<'info, BoundAccount>,
    /// CHECK: Seed validation proves this is the account's vault PDA.
    #[account(
        seeds = [VAULT_SEED, account.key().as_ref()],
        bump = account.vault_bump
    )]
    pub vault: UncheckedAccount<'info>,
    pub mint: InterfaceAccount<'info, Mint>,
    pub controller_token: InterfaceAccount<'info, TokenAccount>,
    pub controller: Signer<'info>,
    pub token_program: Interface<'info, TokenInterface>,
    /// CHECK: The executable constraint and CPI runtime validate the target program.
    #[account(executable)]
    pub target_program: UncheckedAccount<'info>,
}

#[account]
#[derive(InitSpace)]
pub struct BoundAccount {
    pub version: u8,
    pub mint: Pubkey,
    pub token_program: Pubkey,
    pub salt: [u8; 32],
    pub account_bump: u8,
    pub vault_bump: u8,
    pub state: u64,
}

fn assert_controller<'info>(
    mint: &InterfaceAccount<'info, Mint>,
    controller_token: &InterfaceAccount<'info, TokenAccount>,
    controller: &Signer<'info>,
    token_program: &Interface<'info, TokenInterface>,
) -> Result<()> {
    require!(
        singleton_shape_is_valid(mint.supply, mint.decimals, controller_token.amount),
        SpheraError::MintNotSingleton
    );
    require_keys_eq!(controller_token.mint, mint.key(), SpheraError::WrongMint);
    require_keys_eq!(
        controller_token.owner,
        controller.key(),
        SpheraError::InvalidController
    );
    require_keys_eq!(
        *mint.to_account_info().owner,
        token_program.key(),
        SpheraError::WrongTokenProgram
    );
    require_keys_eq!(
        *controller_token.to_account_info().owner,
        token_program.key(),
        SpheraError::WrongTokenProgram
    );
    Ok(())
}

fn singleton_shape_is_valid(supply: u64, decimals: u8, controller_amount: u64) -> bool {
    supply == 1 && decimals == 0 && controller_amount == 1
}

#[error_code]
pub enum SpheraError {
    #[msg("The controlling mint must have supply 1, zero decimals, and exactly one held token")]
    MintNotSingleton,
    #[msg("The controller token account belongs to another mint")]
    WrongMint,
    #[msg("The signer does not own the controlling token account")]
    InvalidController,
    #[msg("The token program does not match the account's stored Token or Token-2022 program")]
    WrongTokenProgram,
    #[msg("The vault PDA must appear in the CPI account list")]
    VaultMissingFromCpi,
    #[msg("The program cannot invoke itself through the generic execution path")]
    RecursiveInvocation,
    #[msg("The account state counter overflowed")]
    StateOverflow,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_non_fungible_singletons_control_an_account() {
        assert!(singleton_shape_is_valid(1, 0, 1));
        assert!(!singleton_shape_is_valid(2, 0, 1));
        assert!(!singleton_shape_is_valid(1, 1, 1));
        assert!(!singleton_shape_is_valid(1, 0, 0));
    }

    #[test]
    fn account_and_vault_addresses_are_deterministic() {
        let mint = Pubkey::new_unique();
        let salt = [7_u8; 32];
        let (account, _) =
            Pubkey::find_program_address(&[ACCOUNT_SEED, mint.as_ref(), salt.as_ref()], &crate::ID);
        let (again, _) =
            Pubkey::find_program_address(&[ACCOUNT_SEED, mint.as_ref(), salt.as_ref()], &crate::ID);
        let (vault, _) = Pubkey::find_program_address(&[VAULT_SEED, account.as_ref()], &crate::ID);

        assert_eq!(account, again);
        assert_ne!(account, vault);
    }
}
