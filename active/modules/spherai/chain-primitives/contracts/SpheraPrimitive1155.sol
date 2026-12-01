// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {ERC1155} from "@openzeppelin/contracts/token/ERC1155/ERC1155.sol";
import {ERC1155Supply} from "@openzeppelin/contracts/token/ERC1155/extensions/ERC1155Supply.sol";

/// @notice Fully on-chain, dependency-aware primitives for instruments and generative works.
/// @dev Content bytes are deliberately stored on chain. Large media should be synthesized from compact code/data.
contract SpheraPrimitive1155 is ERC1155Supply {
    enum PrimitiveKind {
        Control,
        Score,
        DSP,
        Sample,
        Renderer,
        Palette,
        Behavior,
        Manifest
    }

    struct Primitive {
        address author;
        PrimitiveKind kind;
        uint64 createdAt;
        bytes32 contentHash;
        string name;
        string mediaType;
    }

    error EmptyContent();
    error InvalidSupply();
    error MissingDependency(uint256 id);

    event PrimitiveCreated(
        uint256 indexed id,
        address indexed author,
        PrimitiveKind indexed kind,
        uint256 supply,
        bytes32 contentHash
    );

    uint256 private _nonce;
    mapping(uint256 id => Primitive) private _primitives;
    mapping(uint256 id => bytes) private _content;
    mapping(uint256 id => uint256[]) private _dependencies;

    constructor() ERC1155("") {}

    function create(
        string calldata name,
        PrimitiveKind kind,
        string calldata mediaType,
        bytes calldata content,
        uint256[] calldata dependencies,
        uint256 supply
    ) external returns (uint256 id) {
        if (content.length == 0) revert EmptyContent();
        if (supply == 0) revert InvalidSupply();

        for (uint256 i; i < dependencies.length; ++i) {
            if (_primitives[dependencies[i]].author == address(0)) {
                revert MissingDependency(dependencies[i]);
            }
        }

        bytes32 contentHash = keccak256(content);
        bytes32 creation = keccak256(abi.encode(address(this), block.chainid, msg.sender, _nonce++));
        bytes32 descriptor = keccak256(abi.encode(kind, name, mediaType, contentHash, dependencies));
        id = uint256(keccak256(abi.encode(creation, descriptor)));

        _primitives[id] = Primitive({
            author: msg.sender,
            kind: kind,
            createdAt: uint64(block.timestamp),
            contentHash: contentHash,
            name: name,
            mediaType: mediaType
        });
        _content[id] = content;
        _dependencies[id] = dependencies;
        _mint(msg.sender, id, supply, "");
        emit PrimitiveCreated(id, msg.sender, kind, supply, contentHash);
    }

    function primitive(uint256 id)
        external
        view
        returns (Primitive memory metadata, bytes memory content, uint256[] memory dependencies)
    {
        return (_primitives[id], _content[id], _dependencies[id]);
    }

    function primitiveExists(uint256 id) external view returns (bool) {
        return _primitives[id].author != address(0);
    }

    function uri(uint256 id) public view override returns (string memory) {
        if (_primitives[id].author == address(0)) return "";
        return string.concat("sphera:onchain:", _toHex(id));
    }

    function _toHex(uint256 value) private pure returns (string memory) {
        bytes16 symbols = "0123456789abcdef";
        bytes memory buffer = new bytes(64);
        for (uint256 i; i < 64; ++i) {
            buffer[63 - i] = symbols[value & 0xf];
            value >>= 4;
        }
        return string(buffer);
    }
}
