# -*- coding: utf-8 -*-
import os
from setuptools import setup, find_packages

setup(
    name="ffmpeg_audio",
    version="1.0.0",
    author="Dev",
    description="A lightweight Python audio converter leveraging ultra-stripped, bundled FFmpeg binaries.",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "ffmpeg_audio": [
            "bin/linux_x64/ffmpeg"
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.7',
)