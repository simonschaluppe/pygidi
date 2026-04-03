
import logging
from pygidi.logging_utils import configure_logging
configure_logging(level=logging.DEBUG)

from pexl.utils.excel import read_project

from pygidi.app import App

from dv.scenes.demo_scene import DemoScene


def main():
    project = read_project("few_examples.xlsx")
    district = project.get("Gründerzeit")
    scenario = district.scenarios[0]

    app = App(DemoScene, screen_size=(800,600))
    app.run()


if __name__ == "__main__":
    
    main()