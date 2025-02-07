from setuptools import find_packages, setup

package_name = 'local_planning'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ABHIJITH_B',
    maintainer_email='Abhijith.Balakrishnan@stud.hs-coburg.de',
    description='TODO: Package description',
    license='Apache License 2.0',
    # tests_require=['pytest'],
    entry_points={

        'console_scripts': [
            'local_planner = local_planning.local_planner:main',
        ],

    },
)
