// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";

contract Mock721 is ERC721 {
    constructor() ERC721("Sphera Controller", "SPHERE") {}

    function mint(address to, uint256 id) external {
        _safeMint(to, id);
    }
}
