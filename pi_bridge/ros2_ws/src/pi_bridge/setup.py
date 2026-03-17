from setuptools import setup

package_name = 'pi_bridge'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your@email.com',
    description='Raspberry Pi bridge for pipeline inspection robot',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'hardware_interface_node = pi_bridge.hardware_interface_node:main',
            'telemetry_node = pi_bridge.telemetry_node:main',
            'control_node = pi_bridge.control_node:main',
            'video_stream_node = pi_bridge.video_stream_node:main',
            'bridge_node = pi_bridge.bridge_node:main',
        ],
    },
)
