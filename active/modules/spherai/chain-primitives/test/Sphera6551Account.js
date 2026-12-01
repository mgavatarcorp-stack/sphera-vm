const { expect } = require("chai");
const { ethers } = require("hardhat");

const SALT = ethers.ZeroHash;

describe("Sphera chain primitives", function () {
  let deployer;
  let owner;
  let nextOwner;
  let outsider;
  let registry;
  let implementation;
  let nft;
  let primitives;
  let target;
  let chainId;

  beforeEach(async function () {
    [deployer, owner, nextOwner, outsider] = await ethers.getSigners();
    registry = await ethers.deployContract("TestRegistry");
    implementation = await ethers.deployContract("Sphera6551Account");
    nft = await ethers.deployContract("Mock721");
    primitives = await ethers.deployContract("SpheraPrimitive1155");
    target = await ethers.deployContract("CallTarget");
    await Promise.all([
      registry.waitForDeployment(),
      implementation.waitForDeployment(),
      nft.waitForDeployment(),
      primitives.waitForDeployment(),
      target.waitForDeployment()
    ]);
    chainId = (await ethers.provider.getNetwork()).chainId;
  });

  async function accountFor(tokenContract, tokenId) {
    const implementationAddress = await implementation.getAddress();
    const tokenAddress = await tokenContract.getAddress();
    const predicted = await registry.account(
      implementationAddress,
      SALT,
      chainId,
      tokenAddress,
      tokenId
    );
    await registry.createAccount(
      implementationAddress,
      SALT,
      chainId,
      tokenAddress,
      tokenId
    );
    return ethers.getContractAt("Sphera6551Account", predicted);
  }

  async function createPrimitive(signer, supply, dependencies = []) {
    const contract = primitives.connect(signer);
    const tx = await contract.create(
      supply === 1 ? "control filament" : "control edition",
      0,
      "application/javascript",
      ethers.toUtf8Bytes("(x,t)=>Math.sin(x+t)"),
      dependencies,
      supply
    );
    const receipt = await tx.wait();
    const event = receipt.logs
      .map((log) => {
        try { return primitives.interface.parseLog(log); } catch { return null; }
      })
      .find((parsed) => parsed && parsed.name === "PrimitiveCreated");
    return event.args.id;
  }

  it("creates a deterministic ERC-6551 account and follows ERC-721 ownership", async function () {
    await nft.mint(owner.address, 1);
    const account = await accountFor(nft, 1);

    expect(await account.controllerKind()).to.equal(1);
    expect(await account.owner()).to.equal(owner.address);
    expect(await account.isValidSigner(owner.address, "0x")).to.equal("0x523e3260");

    const call = target.interface.encodeFunctionData("setValue", [41]);
    await account.connect(owner).execute(await target.getAddress(), 0, call, 0);
    expect(await target.value()).to.equal(41);
    expect(await target.caller()).to.equal(await account.getAddress());
    expect(await account.state()).to.equal(1);

    await expect(account.connect(outsider).execute(await target.getAddress(), 0, call, 0))
      .to.be.revertedWithCustomError(account, "InvalidSigner")
      .withArgs(outsider.address);

    await nft.connect(owner).transferFrom(owner.address, nextOwner.address, 1);
    expect(await account.owner()).to.equal(nextOwner.address);
    expect(await account.isValidSigner(owner.address, "0x")).to.equal("0x00000000");
    expect(await account.isValidSigner(nextOwner.address, "0x")).to.equal("0x523e3260");
  });

  it("validates normal ERC-1271 signatures for an ERC-721 controller", async function () {
    const wallet = ethers.Wallet.createRandom();
    await nft.mint(wallet.address, 7);
    const account = await accountFor(nft, 7);
    const digest = ethers.keccak256(ethers.toUtf8Bytes("sphera-score-v1"));
    const signature = wallet.signingKey.sign(digest).serialized;

    expect(await account.isValidSignature(digest, signature)).to.equal("0x1626ba7e");
    expect(await account.isValidSignature(digest, "0x1234")).to.equal("0x00000000");
  });

  it("accepts only singleton ERC-1155 IDs as controllers", async function () {
    const singletonId = await createPrimitive(owner, 1);
    const editionId = await createPrimitive(owner, 2);
    const singletonAccount = await accountFor(primitives, singletonId);
    const editionAccount = await accountFor(primitives, editionId);

    expect(await singletonAccount.controllerKind()).to.equal(2);
    expect(await singletonAccount.isValidSigner(owner.address, "0x")).to.equal("0x523e3260");
    expect(await editionAccount.controllerKind()).to.equal(0);
    expect(await editionAccount.isValidSigner(owner.address, "0x")).to.equal("0x00000000");

    const call = target.interface.encodeFunctionData("setValue", [6551]);
    await singletonAccount.connect(owner).execute(await target.getAddress(), 0, call, 0);
    expect(await target.value()).to.equal(6551);
    await expect(editionAccount.connect(owner).execute(await target.getAddress(), 0, call, 0))
      .to.be.revertedWithCustomError(editionAccount, "InvalidSigner");
  });

  it("supports ERC-1271 envelopes and safe asset receipt for singleton ERC-1155", async function () {
    const wallet = ethers.Wallet.createRandom().connect(ethers.provider);
    await deployer.sendTransaction({ to: wallet.address, value: ethers.parseEther("1") });
    const rootId = await createPrimitive(wallet, 1);
    const assetId = await createPrimitive(owner, 5, [rootId]);
    const account = await accountFor(primitives, rootId);

    const digest = ethers.keccak256(ethers.toUtf8Bytes("mutable-performance-state"));
    const inner = wallet.signingKey.sign(digest).serialized;
    const envelope = ethers.concat([wallet.address, inner]);
    expect(await account.isValidSignature(digest, envelope)).to.equal("0x1626ba7e");

    await primitives.connect(owner).safeTransferFrom(
      owner.address,
      await account.getAddress(),
      assetId,
      1,
      "0x"
    );
    expect(await primitives.balanceOf(await account.getAddress(), assetId)).to.equal(1);
  });

  it("blocks an obvious attempt to transfer the bound token into its own account", async function () {
    await nft.mint(owner.address, 99);
    const account = await accountFor(nft, 99);
    await nft.connect(owner).approve(await account.getAddress(), 99);
    const transfer = nft.interface.encodeFunctionData(
      "safeTransferFrom(address,address,uint256)",
      [owner.address, await account.getAddress(), 99]
    );

    await expect(account.connect(owner).execute(await nft.getAddress(), 0, transfer, 0))
      .to.be.revertedWithCustomError(account, "BoundTokenSelfTransfer");
  });

  it("stores code/data and explicit primitive dependencies fully on chain", async function () {
    const scoreId = await createPrimitive(owner, 1);
    const rendererId = await createPrimitive(owner, 3, [scoreId]);
    const [metadata, content, dependencies] = await primitives.primitive(rendererId);

    expect(metadata.author).to.equal(owner.address);
    expect(metadata.contentHash).to.equal(ethers.keccak256(content));
    expect(ethers.toUtf8String(content)).to.equal("(x,t)=>Math.sin(x+t)");
    expect(dependencies).to.deep.equal([scoreId]);
    expect(await primitives["totalSupply(uint256)"](scoreId)).to.equal(1);
    expect(await primitives["totalSupply(uint256)"](rendererId)).to.equal(3);
  });
});
