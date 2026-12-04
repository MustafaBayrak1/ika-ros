from setuptools import find_packages, setup

package_name = 'deneyap_ugv'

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
    maintainer='Grup Kartallar',
    maintainer_email='kartallar@ornek.com',
    description='Deneyap UGV grup paketi',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'durum_yayinci = deneyap_ugv.durum_yayinci:main',
            'cizgi_izleyici = deneyap_ugv.cizgi_izleyici:main',
        ],
    },
)
