from setuptools import setup, find_packages
import os
from glob import glob


package_name = 'path_planning_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
         #  Add YAML files from config folder
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='tarek',
    maintainer_email='tar5361s@hs-coburg.de',
    description='Path planning package',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'path_planning_node = path_planning_pkg.path_planning_node:main',
        ],
    },
)
