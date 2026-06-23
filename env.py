import os

from dotenv import load_dotenv
load_dotenv()

POSTGRES_URL = os.environ['POSTGRES_URL']
GITHUB_APP_ID = os.environ['GITHUB_APP_ID']
GITHUB_PRIVATE_KEY_PATH = os.environ['GITHUB_PRIVATE_KEY_PATH']

