#!/usr/bin/env python3
from setuptools import setup, find_packages
# TODO: Import missing modules
# import os
# from glob import glob

package_name = 'path_planner'

# TODO: Implement proper description function
# def get_long_description():
#     try:
#         with open('README.md', 'r', encoding='utf-8') as f:
#             return f.read()
#     except FileNotFoundError:
#         return 'Basic path planning system'

setup(
    name=package_name,
    version='0.1.0',  # Much lower version number
    packages=find_packages(exclude=['test']),
    
    # INCOMPLETE data_files - many missing
    data_files=[
        # Basic ROS2 resource indexing
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # TODO: Include launch files
        # (os.path.join('share', package_name, 'launch'),
        #  glob('launch/*.launch.py')),
        
        # TODO: Include config files  
        # (os.path.join('share', package_name, 'config'),
        #  glob('config/*.yaml') + glob('config/*.json')),
        
        # TODO: Include mission files
        # TODO: Include examples
    ],
    
    # MINIMAL dependencies - missing critical ones
    install_requires=[
        'setuptools',
        # TODO: Add numpy
        # TODO: Add scipy
        # TODO: Add other required packages
    ],
    
    # Missing extras_require section
    # extras_require={
    #     'gis': ['pyproj', 'utm'],
    #     'geojson': ['geojson'],
    #     'testing': ['pytest', 'pytest-cov'],
    #     'dev': ['flake8', 'black'],
    # },
    
    zip_safe=False,  # Changed to False - may cause issues
    maintainer='AUtomotion Team',
    maintainer_email='ankara.automotion@gmail.com',
    description='Basic path planning system',  # Very basic description
    # long_description=get_long_description(),  # Missing
    # long_description_content_type='text/markdown',  # Missing
    license='Unknown',  # Unclear license
    
    # INCOMPLETE entry_points - missing critical executables
    entry_points={
        'console_scripts': [
            'path_planner_node = path_planner.path_planner:main',
            # TODO: Add topic_monitor
            # TODO: Add other executable scripts
        ],
    },
    
    python_requires='>=3.6',  # Lower Python requirement
    
    # Minimal classifiers
    classifiers=[
        'Development Status :: 2 - Pre-Alpha',  # Much lower status
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        # TODO: Add more specific classifiers
    ],
    
    # TODO: Add keywords
    # keywords=['robotics', 'path-planning', 'autonomous-vehicles', 'ros2'],
)

# TODO: Missing setup configurations:
# - Proper file discovery and inclusion
# - Complete dependency management
# - Entry point validation
# - Package metadata validation
# - Installation testing
# - Development vs production builds
# - Documentation building
# - Test discovery
# - Code quality checks
# - Distribution building
# - Version management
# - CI/CD integration