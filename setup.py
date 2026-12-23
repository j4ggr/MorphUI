"""
Setup configuration for MorphUI
"""

import tomllib
from pathlib import Path

from setuptools import setup, find_packages

root = Path(__file__).resolve().parent
project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
long_description = (root / "README.md").read_text(encoding="utf-8")

setup(
    name="morphui",
    version=project["version"],
    author="j4ggr",
    author_email="",
    description="A creative and flexible UI extension for Kivy",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/j4ggr/MorphUI",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.13",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: User Interfaces",
    ],
    python_requires=project["requires-python"],
    install_requires=project["dependencies"],
    extras_require={
        **project["optional-dependencies"],
        "dev": [
            "pytest>=6.0",
            "pytest-cov",
            "black",
            "flake8",
        ],
    },
    keywords="kivy ui widgets gui mobile desktop",
    project_urls={
        "Bug Reports": "https://github.com/j4ggr/MorphUI/issues",
        "Source": "https://github.com/j4ggr/MorphUI",
    },
)