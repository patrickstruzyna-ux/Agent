from setuptools import setup, find_packages

setup(
    name='codemaster',
    version='0.1.0',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'click',
        'chardet',
    ],
    entry_points={
        'console_scripts': [
            'codemaster=src.cli:cli',
        ],
    },
)