from typing import Dict, List, Optional
from .interfaces import CodeGenerationRequest, CodeGenerationResult, ProjectType

class BlockchainApplicationGenerator:
    """Generator for blockchain applications and smart contracts."""
    
    def __init__(self):
        self.supported_languages = ['solidity', 'javascript', 'python']
        self.supported_blockchains = ['ethereum', 'polygon', 'binance', 'avalanche']
        self.supported_frameworks = ['hardhat', 'truffle', 'foundry', 'web3py', 'ethers']
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported programming languages."""
        return self.supported_languages
    
    def get_supported_project_types(self) -> List[str]:
        """Get list of supported project types."""
        return ['smart_contract', 'dapp', 'defi', 'nft', 'dao', 'token']
    
    def get_supported_frameworks(self) -> List[str]:
        """Get list of supported blockchain frameworks."""
        return self.supported_frameworks
    
    def get_framework_info(self, framework: str) -> Dict[str, str]:
        """Get information about a specific framework."""
        framework_info = {
            'hardhat': {
                'description': 'Ethereum development environment for professionals',
                'language': 'javascript',
                'blockchain': 'ethereum',
                'features': 'Testing, debugging, deployment'
            }
    
    def _get_defi_templates(self) -> Dict[str, str]:
        """Get DeFi contract templates."""
        return {
            'contracts/SimpleSwap.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

contract SimpleSwap is Ownable, ReentrancyGuard {
    mapping(address => uint256) public liquidityPool;
    mapping(address => bool) public supportedTokens;
    
    uint256 public constant FEE_RATE = 30; // 0.3%
    uint256 public constant FEE_DENOMINATOR = 10000;
    
    event TokenSwapped(address indexed user, address indexed tokenIn, address indexed tokenOut, uint256 amountIn, uint256 amountOut);
    event LiquidityAdded(address indexed provider, address indexed token, uint256 amount);
    event LiquidityRemoved(address indexed provider, address indexed token, uint256 amount);
    
    constructor(address initialOwner) Ownable(initialOwner) {}
    
    function addSupportedToken(address token) external onlyOwner {
        supportedTokens[token] = true;
    }
    
    function removeSupportedToken(address token) external onlyOwner {
        supportedTokens[token] = false;
    }
    
    function addLiquidity(address token, uint256 amount) external nonReentrant {
        require(supportedTokens[token], "Token not supported");
        require(amount > 0, "Amount must be greater than 0");
        
        IERC20(token).transferFrom(msg.sender, address(this), amount);
        liquidityPool[token] += amount;
        
        emit LiquidityAdded(msg.sender, token, amount);
    }
    
    function removeLiquidity(address token, uint256 amount) external onlyOwner nonReentrant {
        require(liquidityPool[token] >= amount, "Insufficient liquidity");
        
        liquidityPool[token] -= amount;
        IERC20(token).transfer(msg.sender, amount);
        
        emit LiquidityRemoved(msg.sender, token, amount);
    }
    
    function swap(address tokenIn, address tokenOut, uint256 amountIn) external nonReentrant {
        require(supportedTokens[tokenIn] && supportedTokens[tokenOut], "Tokens not supported");
        require(amountIn > 0, "Amount must be greater than 0");
        
        uint256 fee = (amountIn * FEE_RATE) / FEE_DENOMINATOR;
        uint256 amountInAfterFee = amountIn - fee;
        
        // Simple 1:1 swap for demonstration
        uint256 amountOut = amountInAfterFee;
        require(liquidityPool[tokenOut] >= amountOut, "Insufficient liquidity");
        
        IERC20(tokenIn).transferFrom(msg.sender, address(this), amountIn);
        liquidityPool[tokenIn] += amountInAfterFee;
        liquidityPool[tokenOut] -= amountOut;
        IERC20(tokenOut).transfer(msg.sender, amountOut);
        
        emit TokenSwapped(msg.sender, tokenIn, tokenOut, amountIn, amountOut);
    }
    
    function getPoolBalance(address token) external view returns (uint256) {
        return liquidityPool[token];
    }
}''',
            'scripts/deploy.js': '''const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();
    
    console.log("Deploying contracts with the account:", deployer.address);
    console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());
    
    const SimpleSwap = await ethers.getContractFactory("SimpleSwap");
    const swap = await SimpleSwap.deploy(deployer.address);
    
    await swap.waitForDeployment();
    
    console.log("SimpleSwap deployed to:", await swap.getAddress());
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/SimpleSwap.test.js': '''const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("SimpleSwap", function () {
    let swap;
    let owner;
    let addr1;
    
    beforeEach(async function () {
        [owner, addr1] = await ethers.getSigners();
        
        const SimpleSwap = await ethers.getContractFactory("SimpleSwap");
        swap = await SimpleSwap.deploy(owner.address);
        await swap.waitForDeployment();
    });
    
    describe("Deployment", function () {
        it("Should set the right owner", async function () {
            expect(await swap.owner()).to.equal(owner.address);
        });
    });
    
    describe("Token Management", function () {
        it("Should add supported token", async function () {
            const tokenAddress = "0x1234567890123456789012345678901234567890";
            await swap.addSupportedToken(tokenAddress);
            expect(await swap.supportedTokens(tokenAddress)).to.be.true;
        });
        
        it("Should remove supported token", async function () {
            const tokenAddress = "0x1234567890123456789012345678901234567890";
            await swap.addSupportedToken(tokenAddress);
            await swap.removeSupportedToken(tokenAddress);
            expect(await swap.supportedTokens(tokenAddress)).to.be.false;
        });
    });
});'''
        }
    
    def _get_dao_templates(self) -> Dict[str, str]:
        """Get DAO contract templates."""
        return {
            'contracts/SimpleDAO.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract SimpleDAO is Ownable {
    struct Proposal {
        uint256 id;
        string description;
        uint256 amount;
        address payable recipient;
        uint256 votes;
        uint256 deadline;
        bool executed;
        mapping(address => bool) voters;
    }
    
    IERC20 public governanceToken;
    mapping(uint256 => Proposal) public proposals;
    uint256 public proposalCount;
    uint256 public constant VOTING_PERIOD = 7 days;
    uint256 public constant QUORUM = 1000 * 10**18; // 1000 tokens
    
    event ProposalCreated(uint256 indexed proposalId, string description, uint256 amount, address recipient);
    event VoteCast(uint256 indexed proposalId, address indexed voter, uint256 weight);
    event ProposalExecuted(uint256 indexed proposalId);
    
    constructor(address _governanceToken, address initialOwner) Ownable(initialOwner) {
        governanceToken = IERC20(_governanceToken);
    }
    
    function createProposal(string memory description, uint256 amount, address payable recipient) external {
        require(governanceToken.balanceOf(msg.sender) >= 100 * 10**18, "Insufficient tokens to create proposal");
        
        proposalCount++;
        Proposal storage newProposal = proposals[proposalCount];
        newProposal.id = proposalCount;
        newProposal.description = description;
        newProposal.amount = amount;
        newProposal.recipient = recipient;
        newProposal.deadline = block.timestamp + VOTING_PERIOD;
        
        emit ProposalCreated(proposalCount, description, amount, recipient);
    }
    
    function vote(uint256 proposalId) external {
        Proposal storage proposal = proposals[proposalId];
        require(block.timestamp < proposal.deadline, "Voting period ended");
        require(!proposal.voters[msg.sender], "Already voted");
        
        uint256 voterBalance = governanceToken.balanceOf(msg.sender);
        require(voterBalance > 0, "No voting power");
        
        proposal.voters[msg.sender] = true;
        proposal.votes += voterBalance;
        
        emit VoteCast(proposalId, msg.sender, voterBalance);
    }
    
    function executeProposal(uint256 proposalId) external {
        Proposal storage proposal = proposals[proposalId];
        require(block.timestamp >= proposal.deadline, "Voting period not ended");
        require(!proposal.executed, "Proposal already executed");
        require(proposal.votes >= QUORUM, "Quorum not reached");
        require(address(this).balance >= proposal.amount, "Insufficient contract balance");
        
        proposal.executed = true;
        proposal.recipient.transfer(proposal.amount);
        
        emit ProposalExecuted(proposalId);
    }
    
    function getProposal(uint256 proposalId) external view returns (
        uint256 id,
        string memory description,
        uint256 amount,
        address recipient,
        uint256 votes,
        uint256 deadline,
        bool executed
    ) {
        Proposal storage proposal = proposals[proposalId];
        return (
            proposal.id,
            proposal.description,
            proposal.amount,
            proposal.recipient,
            proposal.votes,
            proposal.deadline,
            proposal.executed
        );
    }
    
    function hasVoted(uint256 proposalId, address voter) external view returns (bool) {
        return proposals[proposalId].voters[voter];
    }
    
    receive() external payable {}
}''',
            'scripts/deploy.js': '''const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();
    
    console.log("Deploying contracts with the account:", deployer.address);
    console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());
    
    // Deploy governance token first (you might want to deploy a separate token contract)
    const governanceTokenAddress = "0x1234567890123456789012345678901234567890"; // Replace with actual token address
    
    const SimpleDAO = await ethers.getContractFactory("SimpleDAO");
    const dao = await SimpleDAO.deploy(governanceTokenAddress, deployer.address);
    
    await dao.waitForDeployment();
    
    console.log("SimpleDAO deployed to:", await dao.getAddress());
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/SimpleDAO.test.js': '''const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("SimpleDAO", function () {
    let dao;
    let governanceToken;
    let owner;
    let addr1;
    let addr2;
    
    beforeEach(async function () {
        [owner, addr1, addr2] = await ethers.getSigners();
        
        // Deploy a mock governance token
        const Token = await ethers.getContractFactory("{{PROJECT_NAME}}Token");
        governanceToken = await Token.deploy(owner.address);
        await governanceToken.waitForDeployment();
        
        const SimpleDAO = await ethers.getContractFactory("SimpleDAO");
        dao = await SimpleDAO.deploy(await governanceToken.getAddress(), owner.address);
        await dao.waitForDeployment();
        
        // Transfer some tokens to addr1 for voting
        await governanceToken.transfer(addr1.address, ethers.parseEther("1000"));
    });
    
    describe("Deployment", function () {
        it("Should set the right owner", async function () {
            expect(await dao.owner()).to.equal(owner.address);
        });
        
        it("Should set the governance token", async function () {
            expect(await dao.governanceToken()).to.equal(await governanceToken.getAddress());
        });
    });
    
    describe("Proposals", function () {
        it("Should create a proposal", async function () {
            await dao.connect(addr1).createProposal("Test proposal", ethers.parseEther("1"), addr2.address);
            
            const proposal = await dao.getProposal(1);
            expect(proposal.description).to.equal("Test proposal");
            expect(proposal.amount).to.equal(ethers.parseEther("1"));
            expect(proposal.recipient).to.equal(addr2.address);
        });
        
        it("Should allow voting on proposals", async function () {
            await dao.connect(addr1).createProposal("Test proposal", ethers.parseEther("1"), addr2.address);
            await dao.connect(addr1).vote(1);
            
            const proposal = await dao.getProposal(1);
            expect(proposal.votes).to.equal(ethers.parseEther("1000"));
        });
    });
});'''
        }
    
    def _get_basic_contract_templates(self) -> Dict[str, str]:
        """Get basic smart contract templates."""
        return {
            'contracts/{{PROJECT_NAME}}.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";

contract {{PROJECT_NAME}} is Ownable {
    string public name;
    mapping(address => uint256) public balances;
    
    event BalanceUpdated(address indexed user, uint256 newBalance);
    
    constructor(string memory _name, address initialOwner) Ownable(initialOwner) {
        name = _name;
    }
    
    function updateBalance(address user, uint256 amount) external onlyOwner {
        balances[user] = amount;
        emit BalanceUpdated(user, amount);
    }
    
    function getBalance(address user) external view returns (uint256) {
        return balances[user];
    }
    
    function setName(string memory _name) external onlyOwner {
        name = _name;
    }
}''',
            'scripts/deploy.js': '''const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();
    
    console.log("Deploying contracts with the account:", deployer.address);
    console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());
    
    const Contract = await ethers.getContractFactory("{{PROJECT_NAME}}");
    const contract = await Contract.deploy("{{PROJECT_NAME}}", deployer.address);
    
    await contract.waitForDeployment();
    
    console.log("{{PROJECT_NAME}} deployed to:", await contract.getAddress());
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/{{PROJECT_NAME}}.test.js': '''const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("{{PROJECT_NAME}}", function () {
    let contract;
    let owner;
    let addr1;
    
    beforeEach(async function () {
        [owner, addr1] = await ethers.getSigners();
        
        const Contract = await ethers.getContractFactory("{{PROJECT_NAME}}");
        contract = await Contract.deploy("{{PROJECT_NAME}}", owner.address);
        await contract.waitForDeployment();
    });
    
    describe("Deployment", function () {
        it("Should set the right owner", async function () {
            expect(await contract.owner()).to.equal(owner.address);
        });
        
        it("Should set the right name", async function () {
            expect(await contract.name()).to.equal("{{PROJECT_NAME}}");
        });
    });
    
    describe("Balance Management", function () {
        it("Should update balance", async function () {
            await contract.updateBalance(addr1.address, 100);
            expect(await contract.getBalance(addr1.address)).to.equal(100);
        });
        
        it("Should emit BalanceUpdated event", async function () {
            await expect(contract.updateBalance(addr1.address, 100))
                .to.emit(contract, "BalanceUpdated")
                .withArgs(addr1.address, 100);
        });
    });
});'''
        },
            'truffle': {
                'description': 'Development framework for Ethereum',
                'language': 'javascript', 
                'blockchain': 'ethereum',
                'features': 'Testing, migration, deployment'
            },
            'foundry': {
                'description': 'Fast, portable and modular toolkit for Ethereum',
                'language': 'solidity',
                'blockchain': 'ethereum', 
                'features': 'Testing, fuzzing, deployment'
            },
            'web3py': {
                'description': 'Python library for interacting with Ethereum',
                'language': 'python',
                'blockchain': 'ethereum',
                'features': 'Smart contract interaction, wallet management'
            },
            'ethers': {
                'description': 'Complete Ethereum library and wallet implementation',
                'language': 'javascript',
                'blockchain': 'ethereum',
                'features': 'Contract interaction, wallet, providers'
            }
        }
        return framework_info.get(framework, {})
    
    def _detect_framework(self, prompt: str) -> str:
        """Detect the most appropriate framework based on the prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection patterns
        if any(word in prompt_lower for word in ['hardhat', 'hardhat.config']):
            return 'hardhat'
        elif any(word in prompt_lower for word in ['truffle', 'truffle.config']):
            return 'truffle'
        elif any(word in prompt_lower for word in ['foundry', 'forge', 'anvil']):
            return 'foundry'
        elif any(word in prompt_lower for word in ['web3.py', 'web3py', 'python']):
            return 'web3py'
        elif any(word in prompt_lower for word in ['ethers.js', 'ethers']):
            return 'ethers'
        elif any(word in prompt_lower for word in ['dapp', 'frontend', 'react']):
            return 'hardhat'  # Default for DApps
        elif any(word in prompt_lower for word in ['defi', 'token', 'nft']):
            return 'hardhat'  # Default for DeFi projects
        else:
            return 'hardhat'  # Default framework
    
    def _detect_project_type(self, prompt: str) -> str:
        """Detect the project type based on the prompt."""
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['nft', 'erc721', 'erc1155', 'non-fungible']):
            return 'nft'
        elif any(word in prompt_lower for word in ['token', 'erc20', 'coin', 'currency']):
            return 'token'
        elif any(word in prompt_lower for word in ['defi', 'swap', 'liquidity', 'yield', 'lending']):
            return 'defi'
        elif any(word in prompt_lower for word in ['dao', 'governance', 'voting']):
            return 'dao'
        elif any(word in prompt_lower for word in ['dapp', 'decentralized app', 'web3 app']):
            return 'dapp'
        else:
            return 'smart_contract'  # Default
    
    def _extract_project_name(self, prompt: str) -> str:
        """Extract project name from prompt or generate a default one."""
        # Simple extraction - look for quoted names or use default
        import re
        
        # Look for quoted project names
        quoted_match = re.search(r'["\']([^"\'
]+)["\']', prompt)
        if quoted_match:
            return quoted_match.group(1)
        
        # Look for "called" or "named" patterns
        named_match = re.search(r'(?:called|named)\s+([\w\s]+)', prompt, re.IGNORECASE)
        if named_match:
            return named_match.group(1).strip()
        
        # Default names based on project type
        project_type = self._detect_project_type(prompt)
        defaults = {
            'nft': 'MyNFTCollection',
            'token': 'MyToken', 
            'defi': 'MyDeFiProtocol',
            'dao': 'MyDAO',
            'dapp': 'MyDApp',
            'smart_contract': 'MyContract'
        }
        return defaults.get(project_type, 'MyBlockchainProject')
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate blockchain application code based on the request."""
        try:
            # Detect framework and project type
            framework = self._detect_framework(request.prompt)
            project_type = self._detect_project_type(request.prompt)
            project_name = self._extract_project_name(request.prompt)
            
            # Generate files based on framework
            if framework == 'hardhat':
                files = self.generate_hardhat_project(project_name, project_type)
                message = f"Successfully generated Hardhat {project_type} project: {project_name}"
            elif framework == 'truffle':
                files = self.generate_truffle_project(project_name, project_type)
                message = f"Successfully generated Truffle {project_type} project: {project_name}"
            elif framework == 'foundry':
                files = self.generate_foundry_project(project_name, project_type)
                message = f"Successfully generated Foundry {project_type} project: {project_name}"
            elif framework == 'web3py':
                files = self.generate_web3py_project(project_name, project_type)
                message = f"Successfully generated Web3.py {project_type} project: {project_name}"
            elif framework == 'ethers':
                files = self.generate_ethers_project(project_name, project_type)
                message = f"Successfully generated Ethers.js {project_type} project: {project_name}"
            else:
                # Default to Hardhat
                files = self.generate_hardhat_project(project_name, project_type)
                message = f"Successfully generated Hardhat {project_type} project (default): {project_name}"
                framework = 'hardhat'
            
            return CodeGenerationResult(
                success=True,
                message=message,
                files=files,
                metadata={
                    'framework_used': framework,
                    'project_type': project_type,
                    'language': 'solidity' if framework in ['hardhat', 'truffle', 'foundry'] else 'javascript',
                    'blockchain': 'ethereum'
                }
            )
            
        except Exception as e:
            return CodeGenerationResult(
                success=False,
                error_message=f"Failed to generate blockchain application: {str(e)}",
                files={}
            )
    
    def generate_hardhat_project(self, project_name: str, project_type: str) -> Dict[str, str]:
        """Generate a Hardhat project."""
        templates = self._get_hardhat_templates(project_type)
        files = {}
        
        for file_path, template in templates.items():
            content = template.replace('{{project_name}}', project_name)
            content = content.replace('{{PROJECT_NAME}}', project_name.upper())
            content = content.replace('{{contract_name}}', project_name.replace(' ', ''))
            files[file_path] = content
            
        return files
    
    def _get_hardhat_templates(self, project_type: str) -> Dict[str, str]:
        """Get Hardhat project templates based on project type."""
        base_templates = {
            'package.json': '''{
  "name": "{{project_name}}",
  "version": "1.0.0",
  "description": "{{project_name}} - A blockchain project built with Hardhat",
  "main": "index.js",
  "scripts": {
    "compile": "hardhat compile",
    "test": "hardhat test",
    "deploy": "hardhat run scripts/deploy.js",
    "node": "hardhat node",
    "console": "hardhat console"
  },
  "devDependencies": {
    "@nomicfoundation/hardhat-toolbox": "^4.0.0",
    "hardhat": "^2.19.0"
  },
  "dependencies": {
    "@openzeppelin/contracts": "^5.0.0"
  }
}''',
            'hardhat.config.js': '''require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200
      }
    }
  },
  networks: {
    hardhat: {
      chainId: 1337
    },
    localhost: {
      url: "http://127.0.0.1:8545"
    },
    sepolia: {
      url: process.env.SEPOLIA_URL || "",
      accounts: process.env.PRIVATE_KEY !== undefined ? [process.env.PRIVATE_KEY] : []
    }
  },
  etherscan: {
    apiKey: process.env.ETHERSCAN_API_KEY
  }
};''',
            '.env.example': '''# Network URLs
SEPOLIA_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY
MAINNET_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR-API-KEY

# Private key for deployment (DO NOT commit real private key)
PRIVATE_KEY=your-private-key-here

# Etherscan API key for contract verification
ETHERSCAN_API_KEY=your-etherscan-api-key''',
            '.gitignore': '''node_modules
.env
coverage
coverage.json
typechain
typechain-types

# Hardhat files
cache
artifacts

# IDE
.vscode
.idea''',
            'README.md': '''# {{PROJECT_NAME}}

A blockchain project built with Hardhat.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Compile contracts:
```bash
npm run compile
```

4. Run tests:
```bash
npm run test
```

5. Deploy to local network:
```bash
# Start local node
npm run node

# Deploy (in another terminal)
npm run deploy
```

## Project Structure

- `contracts/` - Smart contracts
- `scripts/` - Deployment scripts
- `test/` - Test files
- `hardhat.config.js` - Hardhat configuration

## Available Scripts

- `npm run compile` - Compile contracts
- `npm run test` - Run tests
- `npm run deploy` - Deploy contracts
- `npm run node` - Start local Hardhat node
- `npm run console` - Open Hardhat console
'''
        }
        
        # Add project-specific templates
        if project_type == 'token':
            base_templates.update(self._get_token_templates())
        elif project_type == 'nft':
            base_templates.update(self._get_nft_templates())
        elif project_type == 'defi':
            base_templates.update(self._get_defi_templates())
        elif project_type == 'dao':
            base_templates.update(self._get_dao_templates())
        else:
            # Default smart contract
            base_templates.update(self._get_basic_contract_templates())
        
        return base_templates
    
    def _get_token_templates(self) -> Dict[str, str]:
        """Get ERC-20 token contract templates."""
        return {
            'contracts/Token.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract {{PROJECT_NAME}}Token is ERC20, Ownable {
    uint256 public constant INITIAL_SUPPLY = 1000000 * 10**18; // 1 million tokens
    
    constructor(address initialOwner) 
        ERC20("{{PROJECT_NAME}} Token", "{{SYMBOL}}")
        Ownable(initialOwner)
    {
        _mint(initialOwner, INITIAL_SUPPLY);
    }
    
    function mint(address to, uint256 amount) public onlyOwner {
        _mint(to, amount);
    }
    
    function burn(uint256 amount) public {
        _burn(msg.sender, amount);
    }
}''',
            'scripts/deploy.js': '''const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();
    
    console.log("Deploying contracts with the account:", deployer.address);
    console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());
    
    const Token = await ethers.getContractFactory("{{PROJECT_NAME}}Token");
    const token = await Token.deploy(deployer.address);
    
    await token.waitForDeployment();
    
    console.log("Token deployed to:", await token.getAddress());
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/Token.test.js': '''const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("{{PROJECT_NAME}}Token", function () {
    let token;
    let owner;
    let addr1;
    let addr2;
    
    beforeEach(async function () {
        [owner, addr1, addr2] = await ethers.getSigners();
        
        const Token = await ethers.getContractFactory("{{PROJECT_NAME}}Token");
        token = await Token.deploy(owner.address);
        await token.waitForDeployment();
    });
    
    describe("Deployment", function () {
        it("Should set the right owner", async function () {
            expect(await token.owner()).to.equal(owner.address);
        });
        
        it("Should assign the total supply of tokens to the owner", async function () {
            const ownerBalance = await token.balanceOf(owner.address);
            expect(await token.totalSupply()).to.equal(ownerBalance);
        });
    });
    
    describe("Transactions", function () {
        it("Should transfer tokens between accounts", async function () {
            await token.transfer(addr1.address, 50);
            const addr1Balance = await token.balanceOf(addr1.address);
            expect(addr1Balance).to.equal(50);
            
            await token.connect(addr1).transfer(addr2.address, 50);
            const addr2Balance = await token.balanceOf(addr2.address);
            expect(addr2Balance).to.equal(50);
        });
        
        it("Should fail if sender doesn't have enough tokens", async function () {
            const initialOwnerBalance = await token.balanceOf(owner.address);
            
            await expect(
                token.connect(addr1).transfer(owner.address, 1)
            ).to.be.revertedWith("ERC20: transfer amount exceeds balance");
            
            expect(await token.balanceOf(owner.address)).to.equal(
                initialOwnerBalance
            );
        });
    });
    
    describe("Minting", function () {
        it("Should allow owner to mint tokens", async function () {
            await token.mint(addr1.address, 100);
            expect(await token.balanceOf(addr1.address)).to.equal(100);
        });
        
        it("Should not allow non-owner to mint tokens", async function () {
            await expect(
                token.connect(addr1).mint(addr2.address, 100)
            ).to.be.revertedWith("Ownable: caller is not the owner");
        });
    });
});'''
        }
    
    def _get_nft_templates(self) -> Dict[str, str]:
        """Get ERC-721 NFT contract templates."""
        return {
            'contracts/NFT.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Counters.sol";

contract {{PROJECT_NAME}}NFT is ERC721, ERC721URIStorage, Ownable {
    using Counters for Counters.Counter;
    Counters.Counter private _tokenIdCounter;
    
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public mintPrice = 0.01 ether;
    
    constructor(address initialOwner) 
        ERC721("{{PROJECT_NAME}} NFT", "{{SYMBOL}}")
        Ownable(initialOwner)
    {}
    
    function mint(address to, string memory uri) public payable {
        require(_tokenIdCounter.current() < MAX_SUPPLY, "Max supply reached");
        require(msg.value >= mintPrice, "Insufficient payment");
        
        uint256 tokenId = _tokenIdCounter.current();
        _tokenIdCounter.increment();
        _safeMint(to, tokenId);
        _setTokenURI(tokenId, uri);
    }
    
    function ownerMint(address to, string memory uri) public onlyOwner {
        require(_tokenIdCounter.current() < MAX_SUPPLY, "Max supply reached");
        
        uint256 tokenId = _tokenIdCounter.current();
        _tokenIdCounter.increment();
        _safeMint(to, tokenId);
        _setTokenURI(tokenId, uri);
    }
    
    function setMintPrice(uint256 _mintPrice) public onlyOwner {
        mintPrice = _mintPrice;
    }
    
    function withdraw() public onlyOwner {
        uint256 balance = address(this).balance;
        payable(owner()).transfer(balance);
    }
    
    function totalSupply() public view returns (uint256) {
        return _tokenIdCounter.current();
    }
    
    // Override required functions
    function tokenURI(uint256 tokenId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (string memory)
    {
        return super.tokenURI(tokenId);
    }
    
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}''',
            'scripts/deploy.js': '''const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();
    
    console.log("Deploying contracts with the account:", deployer.address);
    console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());
    
    const NFT = await ethers.getContractFactory("{{PROJECT_NAME}}NFT");
    const nft = await NFT.deploy(deployer.address);
    
    await nft.waitForDeployment();
    
    console.log("NFT deployed to:", await nft.getAddress());
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/NFT.test.js': '''const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("{{PROJECT_NAME}}NFT", function () {
    let nft;
    let owner;
    let addr1;
    let addr2;
    
    beforeEach(async function () {
        [owner, addr1, addr2] = await ethers.getSigners();
        
        const NFT = await ethers.getContractFactory("{{PROJECT_NAME}}NFT");
        nft = await NFT.deploy(owner.address);
        await nft.waitForDeployment();
    });
    
    describe("Deployment", function () {
        it("Should set the right owner", async function () {
            expect(await nft.owner()).to.equal(owner.address);
        });
        
        it("Should have correct name and symbol", async function () {
            expect(await nft.name()).to.equal("{{PROJECT_NAME}} NFT");
            expect(await nft.symbol()).to.equal("{{SYMBOL}}");
        });
    });
    
    describe("Minting", function () {
        it("Should mint NFT with correct payment", async function () {
            const mintPrice = await nft.mintPrice();
            await nft.connect(addr1).mint(addr1.address, "ipfs://test-uri", {
                value: mintPrice
            });
            
            expect(await nft.balanceOf(addr1.address)).to.equal(1);
            expect(await nft.ownerOf(0)).to.equal(addr1.address);
            expect(await nft.tokenURI(0)).to.equal("ipfs://test-uri");
        });
        
        it("Should fail minting with insufficient payment", async function () {
            await expect(
                nft.connect(addr1).mint(addr1.address, "ipfs://test-uri", {
                    value: ethers.parseEther("0.005")
                })
            ).to.be.revertedWith("Insufficient payment");
        });
        
        it("Should allow owner to mint for free", async function () {
            await nft.ownerMint(addr1.address, "ipfs://test-uri");
            
            expect(await nft.balanceOf(addr1.address)).to.equal(1);
            expect(await nft.ownerOf(0)).to.equal(addr1.address);
        });
    });
});'''
        }
    
    def generate_truffle_project(self, project_name: str, project_type: str) -> Dict[str, str]:
        """Generate a Truffle project."""
        templates = self._get_truffle_templates(project_type)
        files = {}
        
        for file_path, template in templates.items():
            content = template.replace('{{project_name}}', project_name)
            content = content.replace('{{PROJECT_NAME}}', project_name.upper())
            content = content.replace('{{contract_name}}', project_name.replace(' ', ''))
            files[file_path] = content
            
        return files
    
    def _get_truffle_templates(self, project_type: str) -> Dict[str, str]:
        """Get Truffle project templates based on project type."""
        base_templates = {
            'package.json': '''{
  "name": "{{project_name}}",
  "version": "1.0.0",
  "description": "{{project_name}} - A blockchain project built with Truffle",
  "main": "truffle-config.js",
  "scripts": {
    "compile": "truffle compile",
    "test": "truffle test",
    "migrate": "truffle migrate",
    "develop": "truffle develop",
    "console": "truffle console"
  },
  "devDependencies": {
    "@truffle/hdwallet-provider": "^2.1.0",
    "truffle": "^5.11.0"
  },
  "dependencies": {
    "@openzeppelin/contracts": "^5.0.0"
  }
}''',
            'truffle-config.js': '''const HDWalletProvider = require('@truffle/hdwallet-provider');
require('dotenv').config();

module.exports = {
  networks: {
    development: {
      host: "127.0.0.1",
      port: 8545,
      network_id: "*",
      gas: 6721975,
      gasPrice: 20000000000
    },
    sepolia: {
      provider: () => new HDWalletProvider(
        process.env.PRIVATE_KEY,
        process.env.SEPOLIA_URL
      ),
      network_id: 11155111,
      gas: 4000000,
      gasPrice: 10000000000,
      confirmations: 2,
      timeoutBlocks: 200,
      skipDryRun: true
    }
  },
  compilers: {
    solc: {
      version: "0.8.20",
      settings: {
        optimizer: {
          enabled: true,
          runs: 200
        }
      }
    }
  },
  db: {
    enabled: false
  }
};''',
            '.env.example': '''# Private key for deployment (DO NOT commit real private key)
PRIVATE_KEY=your-private-key-here

# Network URLs
SEPOLIA_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY
MAINNET_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR-API-KEY''',
            '.gitignore': '''node_modules
.env
build

# IDE
.vscode
.idea''',
            'README.md': '''# {{PROJECT_NAME}}

A blockchain project built with Truffle.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Compile contracts:
```bash
npm run compile
```

4. Run tests:
```bash
npm run test
```

5. Deploy to local network:
```bash
# Start Ganache or use truffle develop
npm run develop

# Deploy (in truffle console)
migrate
```

## Project Structure

- `contracts/` - Smart contracts
- `migrations/` - Deployment scripts
- `test/` - Test files
- `truffle-config.js` - Truffle configuration

## Available Scripts

- `npm run compile` - Compile contracts
- `npm run test` - Run tests
- `npm run migrate` - Deploy contracts
- `npm run develop` - Start Truffle development console
- `npm run console` - Open Truffle console
'''
        }
        
        # Add migration files
        base_templates['migrations/1_initial_migration.js'] = '''const Migrations = artifacts.require("Migrations");

module.exports = function (deployer) {
  deployer.deploy(Migrations);
};'''
        
        base_templates['migrations/2_deploy_contracts.js'] = '''const {{PROJECT_NAME}} = artifacts.require("{{PROJECT_NAME}}");

module.exports = function (deployer, network, accounts) {
  deployer.deploy({{PROJECT_NAME}}, "{{PROJECT_NAME}}", accounts[0]);
};'''
        
        base_templates['contracts/Migrations.sol'] = '''// SPDX-License-Identifier: MIT
pragma solidity >=0.4.22 <0.9.0;

contract Migrations {
  address public owner = msg.sender;
  uint public last_completed_migration;

  modifier restricted() {
    require(
      msg.sender == owner,
      "This function is restricted to the contract's owner"
    );
    _;
  }

  function setCompleted(uint completed) public restricted {
    last_completed_migration = completed;
  }
}'''
        
        # Add project-specific templates
        if project_type == 'token':
            base_templates.update(self._get_token_templates())
        elif project_type == 'nft':
            base_templates.update(self._get_nft_templates())
        elif project_type == 'defi':
            base_templates.update(self._get_defi_templates())
        elif project_type == 'dao':
            base_templates.update(self._get_dao_templates())
        else:
            # Default smart contract
            base_templates.update(self._get_basic_contract_templates())
        
        return base_templates
    
    def generate_foundry_project(self, project_name: str, project_type: str) -> Dict[str, str]:
        """Generate a Foundry project."""
        templates = self._get_foundry_templates(project_type)
        files = {}
        
        for file_path, template in templates.items():
            content = template.replace('{{project_name}}', project_name)
            content = content.replace('{{PROJECT_NAME}}', project_name.upper())
            content = content.replace('{{contract_name}}', project_name.replace(' ', ''))
            files[file_path] = content
            
        return files
    
    def generate_web3py_project(self, project_name: str, project_type: str) -> Dict[str, str]:
        """Generate a Web3.py project."""
        templates = self._get_web3py_templates(project_type)
        files = {}
        
        for file_path, template in templates.items():
            content = template.replace('{{project_name}}', project_name)
            content = content.replace('{{PROJECT_NAME}}', project_name.upper())
            content = content.replace('{{contract_name}}', project_name.replace(' ', ''))
            files[file_path] = content
            
        return files
    
    def generate_ethers_project(self, project_name: str, project_type: str) -> Dict[str, str]:
        """Generate an Ethers.js project."""
        templates = self._get_ethers_templates(project_type)
        files = {}
        
        for file_path, template in templates.items():
            content = template.replace('{{project_name}}', project_name)
            content = content.replace('{{PROJECT_NAME}}', project_name.upper())
            content = content.replace('{{contract_name}}', project_name.replace(' ', ''))
            files[file_path] = content
            
        return files
    
    def _get_foundry_templates(self, project_type: str) -> Dict[str, str]:
        """Get Foundry project templates."""
        base_templates = {
            'foundry.toml': '''[profile.default]
src = "src"
out = "out"
libs = ["lib"]

[rpc_endpoints]
mainnet = "https://eth-mainnet.g.alchemy.com/v2/YOUR-API-KEY"
sepolia = "https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY"

[etherscan]
mainnet = { key = "${ETHERSCAN_API_KEY}" }
sepolia = { key = "${ETHERSCAN_API_KEY}" }''',
            '.env.example': '''# Private key for deployment (DO NOT commit real private key)
PRIVATE_KEY=your-private-key-here

# API Keys
ETHERSCAN_API_KEY=your-etherscan-api-key
ALCHEMY_API_KEY=your-alchemy-api-key''',
            '.gitignore': '''cache/
out/
.env

# IDE
.vscode
.idea''',
            'README.md': '''# {{PROJECT_NAME}}

A blockchain project built with Foundry.

## Setup

1. Install Foundry:
```bash
curl -L https://foundry.paradigm.xyz | bash
foundryup
```

2. Install dependencies:
```bash
forge install
```

3. Copy environment file:
```bash
cp .env.example .env
```

4. Compile contracts:
```bash
forge build
```

5. Run tests:
```bash
forge test
```

6. Deploy to local network:
```bash
# Start local node
anvil

# Deploy (in another terminal)
forge script script/Deploy.s.sol --rpc-url http://localhost:8545 --private-key $PRIVATE_KEY --broadcast
```

## Project Structure

- `src/` - Smart contracts
- `script/` - Deployment scripts
- `test/` - Test files
- `foundry.toml` - Foundry configuration

## Available Commands

- `forge build` - Compile contracts
- `forge test` - Run tests
- `forge script` - Run deployment scripts
- `forge verify-contract` - Verify contracts on Etherscan
''',
            'script/Deploy.s.sol': '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Script.sol";
import "../src/{{PROJECT_NAME}}.sol";

contract DeployScript is Script {
    function run() external {
        uint256 deployerPrivateKey = vm.envUint("PRIVATE_KEY");
        vm.startBroadcast(deployerPrivateKey);
        
        {{PROJECT_NAME}} contract = new {{PROJECT_NAME}}();
        
        vm.stopBroadcast();
        
        console.log("{{PROJECT_NAME}} deployed to:", address(contract));
    }
}'''
        }
        
        # Add project-specific templates
        if project_type == 'token':
            base_templates.update(self._get_token_templates())
        elif project_type == 'nft':
            base_templates.update(self._get_nft_templates())
        elif project_type == 'defi':
            base_templates.update(self._get_defi_templates())
        elif project_type == 'dao':
            base_templates.update(self._get_dao_templates())
        else:
            # Default smart contract
            base_templates.update(self._get_basic_contract_templates())
        
        return base_templates
    
    def _get_web3py_templates(self, project_type: str) -> Dict[str, str]:
        """Get Web3.py project templates."""
        base_templates = {
            'requirements.txt': '''web3==6.11.0
eth-account==0.9.0
python-dotenv==1.0.0
requests==2.31.0''',
            '.env.example': '''# Private key for deployment (DO NOT commit real private key)
PRIVATE_KEY=your-private-key-here

# Network URLs
SEPOLIA_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY
MAINNET_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR-API-KEY''',
            '.gitignore': '''__pycache__/
*.pyc
*.pyo
*.pyd
.Python
.env
venv/
.venv/

# IDE
.vscode
.idea''',
            'main.py': '''#!/usr/bin/env python3
"""{{PROJECT_NAME}} - Web3.py blockchain application."""

import os
from web3 import Web3
from eth_account import Account
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

class {{PROJECT_NAME}}:
    def __init__(self):
        self.w3 = None
        self.account = None
        self.contract = None
        self.setup_web3()
    
    def setup_web3(self):
        """Initialize Web3 connection."""
        # Connect to Ethereum network
        rpc_url = os.getenv('SEPOLIA_URL', 'http://localhost:8545')
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        if not self.w3.is_connected():
            raise Exception("Failed to connect to Ethereum network")
        
        # Setup account
        private_key = os.getenv('PRIVATE_KEY')
        if private_key:
            self.account = Account.from_key(private_key)
            print(f"Connected with account: {self.account.address}")
    
    def get_balance(self, address=None):
        """Get ETH balance for an address."""
        if address is None:
            address = self.account.address
        
        balance_wei = self.w3.eth.get_balance(address)
        balance_eth = self.w3.from_wei(balance_wei, 'ether')
        return balance_eth
    
    def send_transaction(self, to_address, amount_eth):
        """Send ETH to another address."""
        if not self.account:
            raise Exception("No account configured")
        
        # Build transaction
        transaction = {
            'to': to_address,
            'value': self.w3.to_wei(amount_eth, 'ether'),
            'gas': 21000,
            'gasPrice': self.w3.to_wei('20', 'gwei'),
            'nonce': self.w3.eth.get_transaction_count(self.account.address),
        }
        
        # Sign and send transaction
        signed_txn = self.w3.eth.account.sign_transaction(transaction, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        return tx_hash.hex()

def main():
    """Main function."""
    app = {{PROJECT_NAME}}()
    
    if app.account:
        balance = app.get_balance()
        print(f"Account balance: {balance} ETH")
    else:
        print("No account configured. Please set PRIVATE_KEY in .env file.")

if __name__ == "__main__":
    main()''',
            'README.md': '''# {{PROJECT_NAME}}

A blockchain application built with Web3.py.

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Configure your private key and network URLs in `.env`

4. Run the application:
```bash
python main.py
```

## Features

- Connect to Ethereum networks
- Check account balances
- Send transactions
- Interact with smart contracts

## Project Structure

- `main.py` - Main application
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template

## Usage

```python
from main import {{PROJECT_NAME}}

# Initialize the application
app = {{PROJECT_NAME}}()

# Check balance
balance = app.get_balance()
print(f"Balance: {balance} ETH")

# Send transaction
tx_hash = app.send_transaction("0x...", 0.01)
print(f"Transaction hash: {tx_hash}")
```
'''
        }
        
        return base_templates
    
    def _get_ethers_templates(self, project_type: str) -> Dict[str, str]:
        """Get Ethers.js project templates."""
        base_templates = {
            'package.json': '''{
  "name": "{{project_name}}",
  "version": "1.0.0",
  "description": "A blockchain application built with Ethers.js",
  "main": "index.js",
  "scripts": {
    "start": "node index.js",
    "deploy": "node scripts/deploy.js",
    "test": "mocha test/*.js"
  },
  "dependencies": {
    "ethers": "^6.8.0",
    "dotenv": "^16.3.0"
  },
  "devDependencies": {
    "mocha": "^10.2.0",
    "chai": "^4.3.0"
  }
}''',
            '.env.example': '''# Private key for deployment (DO NOT commit real private key)
PRIVATE_KEY=your-private-key-here

# Network URLs
SEPOLIA_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY
MAINNET_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR-API-KEY''',
            '.gitignore': '''node_modules
.env

# IDE
.vscode
.idea''',
            'index.js': '''const { ethers } = require('ethers');
require('dotenv').config();

class {{PROJECT_NAME}} {
    constructor() {
        this.provider = null;
        this.wallet = null;
        this.contract = null;
        this.setupProvider();
    }
    
    setupProvider() {
        // Connect to Ethereum network
        const rpcUrl = process.env.SEPOLIA_URL || 'http://localhost:8545';
        this.provider = new ethers.JsonRpcProvider(rpcUrl);
        
        // Setup wallet
        if (process.env.PRIVATE_KEY) {
            this.wallet = new ethers.Wallet(process.env.PRIVATE_KEY, this.provider);
            console.log(`Connected with wallet: ${this.wallet.address}`);
        }
    }
    
    async getBalance(address = null) {
        if (!address) {
            address = this.wallet.address;
        }
        
        const balance = await this.provider.getBalance(address);
        return ethers.formatEther(balance);
    }
    
    async sendTransaction(toAddress, amountEth) {
        if (!this.wallet) {
            throw new Error('No wallet configured');
        }
        
        const tx = {
            to: toAddress,
            value: ethers.parseEther(amountEth.toString()),
            gasLimit: 21000,
            gasPrice: ethers.parseUnits('20', 'gwei')
        };
        
        const txResponse = await this.wallet.sendTransaction(tx);
        return txResponse.hash;
    }
}

async function main() {
    const app = new {{PROJECT_NAME}}();
    
    if (app.wallet) {
        const balance = await app.getBalance();
        console.log(`Account balance: ${balance} ETH`);
    } else {
        console.log('No wallet configured. Please set PRIVATE_KEY in .env file.');
    }
}

if (require.main === module) {
    main().catch(console.error);
}

module.exports = {{PROJECT_NAME}};''',
            'scripts/deploy.js': '''const { ethers } = require('ethers');
require('dotenv').config();

async function main() {
    // Setup provider and wallet
    const provider = new ethers.JsonRpcProvider(process.env.SEPOLIA_URL);
    const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, provider);
    
    console.log('Deploying contracts with account:', wallet.address);
    
    // Get account balance
    const balance = await provider.getBalance(wallet.address);
    console.log('Account balance:', ethers.formatEther(balance), 'ETH');
    
    // Deploy contract (example)
    console.log('Contract deployment would go here...');
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });''',
            'test/{{PROJECT_NAME}}.test.js': '''const { expect } = require('chai');
const { ethers } = require('ethers');
const {{PROJECT_NAME}} = require('../index.js');

describe('{{PROJECT_NAME}}', function() {
    let app;
    
    beforeEach(function() {
        app = new {{PROJECT_NAME}}();
    });
    
    it('should initialize provider', function() {
        expect(app.provider).to.not.be.null;
    });
    
    it('should have wallet if private key is provided', function() {
        if (process.env.PRIVATE_KEY) {
            expect(app.wallet).to.not.be.null;
            expect(app.wallet.address).to.be.a('string');
        }
    });
    
    it('should get balance for an address', async function() {
        if (app.wallet) {
            const balance = await app.getBalance();
            expect(balance).to.be.a('string');
        }
    });
});''',
            'README.md': '''# {{PROJECT_NAME}}

A blockchain application built with Ethers.js.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Configure your private key and network URLs in `.env`

4. Run the application:
```bash
npm start
```

## Features

- Connect to Ethereum networks
- Check account balances
- Send transactions
- Interact with smart contracts

## Project Structure

- `index.js` - Main application
- `scripts/` - Deployment scripts
- `test/` - Test files
- `package.json` - Node.js dependencies

## Available Scripts

- `npm start` - Run the application
- `npm run deploy` - Deploy contracts
- `npm test` - Run tests

## Usage

```javascript
const {{PROJECT_NAME}} = require('./index.js');

// Initialize the application
const app = new {{PROJECT_NAME}}();

// Check balance
const balance = await app.getBalance();
console.log(`Balance: ${balance} ETH`);

// Send transaction
const txHash = await app.sendTransaction('0x...', 0.01);
console.log(`Transaction hash: ${txHash}`);
```
'''
        }
        
        return base_templates