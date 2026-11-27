#!/usr/bin/env python
from pathlib import Path

from setuptools import setup

exec(Path("respx2", "__version__.py").read_text())  # Load __version__ into locals

setup(
    name="respx2",
    version=locals()["__version__"],
    license="BSD-3-Clause",
    keywords=["httpx2", "httpcore2", "mock", "responses", "requests", "async", "http"],
    description="A utility for mocking out the Python HTTPX2 and HTTP Core libraries.",
    long_description=Path("README.md").read_text("utf-8"),
    long_description_content_type="text/markdown",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: BSD License",
        "Operating System :: OS Independent",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
    ],
    project_urls={
        "GitHub": "https://github.com/ods/respx2",
        "Changelog": "https://github.com/ods/respx2/blob/master/CHANGELOG.md",
        "Issues": "https://github.com/ods/respx2/issues",
    },
    packages=["respx2"],
    package_data={"respx2": ["py.typed"]},
    entry_points={"pytest11": ["respx2 = respx2.plugin"]},
    include_package_data=True,
    zip_safe=False,
    python_requires=">=3.11",
    install_requires=["httpx2", "httpcore2"],
)
