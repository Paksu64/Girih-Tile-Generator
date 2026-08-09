from generator import GirihGenerator
from renderer import RendererMatplotlib

if __name__ == "__main__":
    gen = GirihGenerator(width=1000, height=1000,
                         sideLength=70, iterations=40, retries=5)

    # Growth strategy: runGen1 (sequential), runGen2 (radial) or runGen3 (queue).
    gen.runGen1()

    renderer = RendererMatplotlib()
    renderer.renderAnimated(gen)
