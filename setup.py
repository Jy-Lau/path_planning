from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'path_planning'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),  # Keep this from the first data_files
        ('share/' + package_name, ['package.xml']),  # Keep this from the first data_files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),  # Keep this from the second data_files
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ABHIJITH_B',
    maintainer_email='Abhijith.Balakrishnan@stud.hs-coburg.de',
    description='TODO: Package description',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'path_planner = path_planning.path_planner:main',
        ],
    },
)
