import sys

from reliabilitystack.stack import demo, review

if __name__ == "__main__":
    review() if "review" in sys.argv else demo()
