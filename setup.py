from setuptools import setup, find_packages

setup(
    name="ai-os",
    version="20.0.0",
    description="A free, open, local-first AI Operating System built in Python",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "psutil>=5.9.0",
        "PyYAML>=6.0",
    ],
    extras_require={
        "api": ["fastapi>=0.110.0", "uvicorn>=0.29.0", "pydantic>=2.0.0"],
        "gui": ["streamlit>=1.32.0"],
        "voice": ["SpeechRecognition>=3.10.0", "pyttsx3>=2.90"],
        "vector": ["chromadb>=0.4.24", "sentence-transformers>=2.6.0"],
    },
    entry_points={
        "console_scripts": [
            "ai-os=interfaces.cli:main",
        ],
    },
    python_requires=">=3.9",
)
