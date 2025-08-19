# setup.py
from setuptools import setup, find_packages

setup(
    name="fastapi-server",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "python-multipart==0.0.6",
        "pillow==10.0.1",
        "python-dotenv==1.0.0",
        "aiofiles==23.2.1",
        "pydantic-settings==2.0.3",
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="A FastAPI server with file upload and static file serving",
    long_description=open("README.md").read() if os.path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/fastapi-server",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)
