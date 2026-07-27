from setuptools import find_packages, setup

setup(
    name="ai-cli",
    version="0.1.0",
    packages=find_packages(include=["ai_cli", "ai_cli.*"]),
    include_package_data=True,
)
