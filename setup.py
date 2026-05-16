from setuptools import setup, find_packages

setup(
    name="vehicle-quality-analyzer",
    version="1.0.0",
    description="Vehicle image quality assessment system",
    author="Taiwo Paul Odejobi",
    packages=find_packages(),
    install_requires=[
        "opencv-python==4.13.0.92",
        "numpy==2.4.4",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
    ],
)
