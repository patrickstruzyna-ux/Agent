#!/usr/bin/env python3
"""Test script for the Blockchain Application Generator."""

import os
import sys
import tempfile
import shutil

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import directly from the file
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'core'))
from blockchain_generator import BlockchainApplicationGenerator
from interfaces import CodeGenerationRequest, CodeGenerationResult

def test_blockchain_generator():
    """Test the BlockchainApplicationGenerator functionality."""
    print("Testing Blockchain Application Generator...")
    
    generator = BlockchainApplicationGenerator()
    
    # Test supported languages
    languages = generator.get_supported_languages()
    print(f"Supported languages: {languages}")
    assert 'solidity' in languages
    assert 'javascript' in languages
    assert 'python' in languages
    
    # Test supported blockchains
    blockchains = generator.get_supported_blockchains()
    print(f"Supported blockchains: {blockchains}")
    assert 'ethereum' in blockchains
    assert 'polygon' in blockchains
    
    # Test supported frameworks
    frameworks = generator.get_supported_frameworks()
    print(f"Supported frameworks: {frameworks}")
    assert 'hardhat' in frameworks
    assert 'truffle' in frameworks
    assert 'foundry' in frameworks
    assert 'web3py' in frameworks
    assert 'ethers' in frameworks
    
    # Test framework detection
    test_cases = [
        ("Create a Hardhat project for token development", "hardhat"),
        ("Build a Truffle smart contract", "truffle"),
        ("Use Foundry for testing", "foundry"),
        ("Python Web3.py application", "web3py"),
        ("Ethers.js dApp frontend", "ethers"),
        ("Simple blockchain app", "hardhat")  # default
    ]
    
    for prompt, expected in test_cases:
        detected = generator._detect_framework(prompt)
        print(f"Prompt: '{prompt}' -> Detected: {detected} (Expected: {expected})")
        assert detected == expected, f"Expected {expected}, got {detected}"
    
    # Test project type detection
    type_cases = [
        ("Create an ERC-20 token", "token"),
        ("Build an NFT marketplace", "nft"),
        ("DeFi lending protocol", "defi"),
        ("DAO governance system", "dao"),
        ("Simple smart contract", "basic")
    ]
    
    for prompt, expected in type_cases:
        detected = generator._detect_project_type(prompt)
        print(f"Prompt: '{prompt}' -> Type: {detected} (Expected: {expected})")
        assert detected == expected, f"Expected {expected}, got {detected}"
    
    # Test project generation for different frameworks
    frameworks_to_test = ['hardhat', 'truffle', 'foundry', 'web3py', 'ethers']
    
    for framework in frameworks_to_test:
        print(f"\nTesting {framework} project generation...")
        
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            request = CodeGenerationRequest(
                prompt=f"Create a {framework} token project",
                project_type="BLOCKCHAIN_APP",
                output_dir=temp_dir,
                language="solidity" if framework in ['hardhat', 'truffle', 'foundry'] else "javascript" if framework == 'ethers' else "python"
            )
            
            result = generator.generate_application(request)
            
            assert isinstance(result, CodeGenerationResult)
            assert result.success
            assert len(result.files_created) > 0
            
            print(f"Generated {len(result.files_created)} files for {framework}")
            
            # Check key files exist
            key_files = {
                'hardhat': ['package.json', 'hardhat.config.js', 'README.md'],
                'truffle': ['package.json', 'truffle-config.js', 'README.md'],
                'foundry': ['foundry.toml', 'README.md'],
                'web3py': ['main.py', 'requirements.txt', 'README.md'],
                'ethers': ['index.js', 'package.json', 'README.md']
            }
            
            for key_file in key_files[framework]:
                file_path = os.path.join(temp_dir, key_file)
                assert os.path.exists(file_path), f"Key file {key_file} not found for {framework}"
                
                # Check file has content
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    assert len(content) > 50, f"File {key_file} seems too short for {framework}"
                    print(f"  ✓ {key_file}: {len(content)} characters")
    
    print("\n✅ All blockchain generator tests passed!")

if __name__ == "__main__":
    test_blockchain_generator()