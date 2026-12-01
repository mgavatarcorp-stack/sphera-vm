// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract CallTarget {
    uint256 public value;
    address public caller;

    function setValue(uint256 next) external payable returns (uint256) {
        value = next;
        caller = msg.sender;
        return next + 1;
    }
}
