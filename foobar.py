import asyncio
import logging
import os
from pprint import pprint

from tqdm import tqdm

import github
import ht_web
from env import POSTGRES_URL, GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH
from save_repos_tsv import save_repos_tsv


async def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S')

    repos = await ht_web.get_repos(POSTGRES_URL)
    installations = {repo.installation_id for repo in repos}

    app_jwt = github.generate_github_app_jwt(GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH)

    async def get_installation_token(installation_id):
        try:
            return {installation_id: await github.get_github_installation_token(app_jwt, installation_id)}
        except Exception as e:
            logging.warning(f'Skipping installation {installation_id}: {e}')
            return {}

    tasks = [asyncio.create_task(get_installation_token(installation_id)) for installation_id in installations]
    installation_tokens = {}
    for task in tqdm(tasks, desc='Getting installation tokens'):
        installation_tokens.update(await task)

    pprint(installation_tokens)

    for repo in repos:
        if repo.installation_id not in installation_tokens:
            logging.warning(f'Skipping repo {repo.id}: no token for installation {repo.installation_id}')
            continue
        repo = await github.get_github_repo(installation_tokens[repo.installation_id], repo.id)
        print(repo['full_name'], repo['updated_at'])

    save_repos_tsv(repos)


if __name__ == '__main__':
    asyncio.run(main())
