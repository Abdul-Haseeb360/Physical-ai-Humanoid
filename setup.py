from setuptools import setup, find_packages

setup(
    name="rag-agent-backend",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "openai>=1.3.6",
        "qdrant-client==1.9.1",
        "cohere>=4.4.0",
        "python-dotenv==1.0.1",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.0.3",
        "pytest==9.0.2",
        "httpx>=0.25.2",
        "beautifulsoup4==4.12.3",
        "slowapi>=0.1.8",
        "tenacity>=8.2.3",
    ],
    python_requires=">=3.8",
)