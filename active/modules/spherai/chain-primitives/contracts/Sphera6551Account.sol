// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {IERC1271} from "@openzeppelin/contracts/interfaces/IERC1271.sol";
import {IERC1155} from "@openzeppelin/contracts/token/ERC1155/IERC1155.sol";
import {IERC1155Receiver} from "@openzeppelin/contracts/token/ERC1155/IERC1155Receiver.sol";
import {IERC721} from "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import {IERC721Receiver} from "@openzeppelin/contracts/token/ERC721/IERC721Receiver.sol";
import {SignatureChecker} from "@openzeppelin/contracts/utils/cryptography/SignatureChecker.sol";
import {IERC165} from "@openzeppelin/contracts/utils/introspection/IERC165.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import {IERC6551Account} from "erc6551/interfaces/IERC6551Account.sol";
import {IERC6551Executable} from "erc6551/interfaces/IERC6551Executable.sol";
import {ERC6551AccountLib} from "erc6551/lib/ERC6551AccountLib.sol";

/// @notice ERC-6551 account extended to accept singleton ERC-1155 tokens as controllers.
/// @dev ERC-1155 control fails closed unless totalSupply(id) exists and returns exactly one.
contract Sphera6551Account is
    IERC165,
    IERC1271,
    IERC6551Account,
    IERC6551Executable,
    IERC721Receiver,
    IERC1155Receiver,
    ReentrancyGuard
{
    enum ControllerKind {
        Unsupported,
        ERC721,
        ERC1155Singleton
    }

    error InvalidSigner(address signer);
    error UnsupportedOperation(uint8 operation);
    error BoundTokenSelfTransfer();

    bytes4 private constant _ERC721_TRANSFER_FROM = 0x23b872dd;
    bytes4 private constant _ERC721_SAFE_TRANSFER_FROM = 0x42842e0e;
    bytes4 private constant _ERC721_SAFE_TRANSFER_FROM_DATA = 0xb88d4fde;
    bytes4 private constant _ERC1155_SAFE_TRANSFER_FROM = 0xf242432a;
    bytes4 private constant _ERC1155_SAFE_BATCH_TRANSFER_FROM = 0x2eb2c2d6;

    uint256 public override state;

    receive() external payable {}

    /// @notice Execute one external CALL. Delegatecall and contract creation are intentionally disabled.
    function execute(address to, uint256 value, bytes calldata data, uint8 operation)
        external
        payable
        override
        nonReentrant
        returns (bytes memory result)
    {
        if (!_isValidSigner(msg.sender)) revert InvalidSigner(msg.sender);
        if (operation != 0) revert UnsupportedOperation(operation);

        _rejectObviousSelfTransfer(to, data);
        unchecked {
            ++state;
        }

        (bool success, bytes memory returned) = to.call{value: value}(data);
        if (!success) {
            assembly {
                revert(add(returned, 0x20), mload(returned))
            }
        }
        return returned;
    }

    function token()
        public
        view
        override
        returns (uint256 chainId, address tokenContract, uint256 tokenId)
    {
        return ERC6551AccountLib.token();
    }

    function controllerKind() public view returns (ControllerKind) {
        (uint256 chainId, address tokenContract, uint256 tokenId) = token();
        if (chainId != block.chainid || tokenContract.code.length == 0) {
            return ControllerKind.Unsupported;
        }

        if (_supportsInterface(tokenContract, type(IERC721).interfaceId)) {
            return ControllerKind.ERC721;
        }
        if (
            _supportsInterface(tokenContract, type(IERC1155).interfaceId)
                && _singletonSupply(tokenContract, tokenId)
        ) {
            return ControllerKind.ERC1155Singleton;
        }
        return ControllerKind.Unsupported;
    }

    /// @notice Returns the ERC-721 owner. ERC-1155 has no ownerOf and therefore returns zero.
    function owner() public view returns (address) {
        if (controllerKind() != ControllerKind.ERC721) return address(0);
        (, address tokenContract, uint256 tokenId) = token();
        try IERC721(tokenContract).ownerOf(tokenId) returns (address tokenOwner) {
            return tokenOwner;
        } catch {
            return address(0);
        }
    }

    function isValidSigner(address signer, bytes calldata)
        external
        view
        override
        returns (bytes4 magicValue)
    {
        return _isValidSigner(signer) ? IERC6551Account.isValidSigner.selector : bytes4(0);
    }

    /// @dev For ERC-721, `signature` is the owner's normal signature. For singleton ERC-1155,
    /// use `abi.encodePacked(controller, controllerSignature)` so contract wallets are supported.
    function isValidSignature(bytes32 hash, bytes memory signature)
        external
        view
        override
        returns (bytes4 magicValue)
    {
        ControllerKind kind = controllerKind();
        if (kind == ControllerKind.ERC721) {
            address tokenOwner = owner();
            if (tokenOwner != address(0) && SignatureChecker.isValidSignatureNow(tokenOwner, hash, signature)) {
                return IERC1271.isValidSignature.selector;
            }
            return bytes4(0);
        }

        if (kind == ControllerKind.ERC1155Singleton && signature.length > 20) {
            address signer;
            assembly {
                signer := shr(96, mload(add(signature, 0x20)))
            }
            if (!_isValidSigner(signer)) return bytes4(0);
            bytes memory innerSignature = _slice(signature, 20);
            if (SignatureChecker.isValidSignatureNow(signer, hash, innerSignature)) {
                return IERC1271.isValidSignature.selector;
            }
        }
        return bytes4(0);
    }

    function supportsInterface(bytes4 interfaceId) public pure override returns (bool) {
        return interfaceId == type(IERC165).interfaceId
            || interfaceId == type(IERC1271).interfaceId
            || interfaceId == type(IERC6551Account).interfaceId
            || interfaceId == type(IERC6551Executable).interfaceId
            || interfaceId == type(IERC721Receiver).interfaceId
            || interfaceId == type(IERC1155Receiver).interfaceId;
    }

    function onERC721Received(address, address, uint256, bytes calldata)
        external
        pure
        override
        returns (bytes4)
    {
        return IERC721Receiver.onERC721Received.selector;
    }

    function onERC1155Received(address, address, uint256, uint256, bytes calldata)
        external
        pure
        override
        returns (bytes4)
    {
        return IERC1155Receiver.onERC1155Received.selector;
    }

    function onERC1155BatchReceived(address, address, uint256[] calldata, uint256[] calldata, bytes calldata)
        external
        pure
        override
        returns (bytes4)
    {
        return IERC1155Receiver.onERC1155BatchReceived.selector;
    }

    function _isValidSigner(address signer) internal view returns (bool) {
        if (signer == address(0)) return false;
        ControllerKind kind = controllerKind();
        if (kind == ControllerKind.ERC721) return signer == owner();
        if (kind != ControllerKind.ERC1155Singleton) return false;

        (, address tokenContract, uint256 tokenId) = token();
        try IERC1155(tokenContract).balanceOf(signer, tokenId) returns (uint256 balance) {
            return balance == 1;
        } catch {
            return false;
        }
    }

    function _supportsInterface(address target, bytes4 interfaceId) internal view returns (bool) {
        try IERC165(target).supportsInterface(interfaceId) returns (bool supported) {
            return supported;
        } catch {
            return false;
        }
    }

    function _singletonSupply(address tokenContract, uint256 tokenId) internal view returns (bool) {
        (bool success, bytes memory result) =
            tokenContract.staticcall(abi.encodeWithSignature("totalSupply(uint256)", tokenId));
        return success && result.length >= 32 && abi.decode(result, (uint256)) == 1;
    }

    function _rejectObviousSelfTransfer(address to, bytes calldata data) internal view {
        (, address tokenContract, uint256 tokenId) = token();
        if (to != tokenContract || data.length < 4) return;

        bytes4 selector = bytes4(data[:4]);
        if (selector == _ERC1155_SAFE_BATCH_TRANSFER_FROM) revert BoundTokenSelfTransfer();

        bool supportedSelector = selector == _ERC721_TRANSFER_FROM
            || selector == _ERC721_SAFE_TRANSFER_FROM
            || selector == _ERC721_SAFE_TRANSFER_FROM_DATA
            || selector == _ERC1155_SAFE_TRANSFER_FROM;
        if (!supportedSelector || data.length < 100) return;

        address recipient;
        uint256 transferredId;
        assembly {
            recipient := calldataload(add(data.offset, 36))
            transferredId := calldataload(add(data.offset, 68))
        }
        if (recipient == address(this) && transferredId == tokenId) revert BoundTokenSelfTransfer();
    }

    function _slice(bytes memory input, uint256 start) internal pure returns (bytes memory output) {
        output = new bytes(input.length - start);
        for (uint256 i; i < output.length; ++i) {
            output[i] = input[i + start];
        }
    }
}
