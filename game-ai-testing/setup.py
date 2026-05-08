from setuptools import setup, find_packages

setup(
    name="game-ai-testing",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "flask",
        "requests",
        "opencv-python",
        "numpy",
    ],
    author="7a-z",
    author_email="contact@7a-z.com",
    description="An AI-driven game automation testing tool",
    url="https://github.com/7a-z/game-ai-testing",
)
