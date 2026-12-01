const { ethers } = require("hardhat");

async function main() {
  const accountImplementation = await ethers.deployContract("Sphera6551Account");
  const primitives = await ethers.deployContract("SpheraPrimitive1155");
  await Promise.all([
    accountImplementation.waitForDeployment(),
    primitives.waitForDeployment()
  ]);

  console.log(JSON.stringify({
    accountImplementation: await accountImplementation.getAddress(),
    primitive1155: await primitives.getAddress(),
    canonicalERC6551Registry: "0x000000006551c19487814612e58FE06813775758"
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
