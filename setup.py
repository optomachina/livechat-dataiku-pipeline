"""
Setup configuration for LiveChat to Dataiku Pipeline
"""
from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

# Read requirements
def read_requirements(filename):
    req_path = os.path.join('requirements', filename)
    if os.path.exists(req_path):
        with open(req_path, 'r') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#') and not line.startswith('-r')]
    return []

setup(
    name="livechat-dataiku-pipeline",
    version="1.0.0",
    description="Data pipeline for extracting LiveChat conversations and loading into Dataiku DSS",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="LiveChat Pipeline Team",
    author_email="team@example.com",
    url="https://github.com/your-org/livechat-dataiku-pipeline",
    
    # Package configuration
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    
    # Dependencies
    install_requires=read_requirements('base.txt'),
    extras_require={
        'dev': read_requirements('dev.txt'),
        'prod': read_requirements('prod.txt'),
        'lambda': read_requirements('lambda.txt'),
    },
    
    # Entry points
    entry_points={
        'console_scripts': [
            'livechat-pipeline=livechat_dataiku.pipeline:main',
        ],
    },
    
    # Classifiers
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Data Engineering",
    ],
    
    # Include package data
    include_package_data=True,
    zip_safe=False,
)