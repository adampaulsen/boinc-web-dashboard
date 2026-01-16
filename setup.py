#!/usr/bin/env python3
"""Setup script for BOINC Web Dashboard"""
from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "BOINC Web Dashboard - A comprehensive monitoring and management system for BOINC clients"

# Read version from package
def get_version():
    version_path = os.path.join(os.path.dirname(__file__), 'boinc_monitor', '__init__.py')
    with open(version_path, 'r') as f:
        for line in f:
            if line.startswith('__version__'):
                return line.split('=')[1].strip().strip('"').strip("'")
    return "1.0.0"

setup(
    name='boinc-web-dashboard',
    version=get_version(),
    description='A comprehensive web-based monitoring and management dashboard for BOINC clients',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='BOINC Web Dashboard Contributors',
    url='https://github.com/yourusername/boinc-web-dashboard',
    packages=find_packages(exclude=['tests', 'tests.*']),
    include_package_data=True,
    package_data={
        'boinc_monitor': [
            'templates/*.py',
            'static/css/*.css',
            'static/js/*.js',
        ],
    },
    python_requires='>=3.8',
    install_requires=[
        'Flask>=2.0.0,<3.0.0',
        'requests>=2.25.0',
        'flask-caching>=2.0.0',
        'flask-socketio>=5.0.0',
        'python-socketio>=5.0.0',
        'flask-limiter>=3.0.0',
        'marshmallow>=3.0.0',
        'alembic>=1.0.0',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-flask>=1.2.0',
            'pytest-mock>=3.0.0',
        ],
        'docs': [
            'flask-restx>=1.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'boinc-web=boinc_monitor.__main__:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Scientific/Engineering',
        'Topic :: System :: Distributed Computing',
    ],
    keywords='boinc distributed-computing monitoring dashboard web',
)
