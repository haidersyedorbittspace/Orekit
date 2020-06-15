from setuptools import setup, find_packages


setup(
    name='orekit_jpype',
    version='0.1',
    packages= find_packages(),
    install_requires=[
        'jpype1',
      ],
    package_dir = {'orekit_jpype':'orekit_jpype'},
    package_data={'': ['*.xls', '*.txt', '*.jar','*.rst', '*.zip', '*.enaml', '*']},
    include_package_data=True,
    license='apache',
    author='Petrus Hyvonen',
    author_email='petrus.hyvonen@gmail.com',
    description='None',
    zip_safe = False
)
