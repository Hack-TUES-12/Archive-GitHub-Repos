import asyncio
import logging
import os
from pprint import pprint

from tqdm import tqdm

import github
import ht_web
from env import POSTGRES_URL, GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH
from save_repos_tsv import save_repos_tsv

logger = logging.getLogger(__name__)


async def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S')

    repos = await ht_web.get_repos(POSTGRES_URL)
    installations = {repo.installation_id for repo in repos}

    logger.info(f'Preparing access tokens for %d installations (%d repos)', len(installations), len(repos))
    app_jwt = github.generate_github_app_jwt(GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH)

    async def get_installation_token(installation_id):
        try:
            return {installation_id: await github.get_github_installation_token(app_jwt, installation_id)}
        except Exception as e:
            logger.warning(f'Skipping installation {installation_id}: {e}')
            return {}

    tasks = [asyncio.create_task(get_installation_token(installation_id)) for installation_id in installations]
    installation_tokens = {}
    for task in tqdm(tasks, desc='Getting installation tokens'):
        installation_tokens.update(await task)

    pprint(installation_tokens)
    logger.info('Got access tokens for %d installations', len(installation_tokens))

    print('Do you want to unarchive all repos?')
    print('Type "Unarchive all repos, please" to continue')
    while input() != 'Unarchive all repos, please':
        print('Type "Unarchive all repos, please" to continue')

    tasks = []
    for repo in repos:
        if repo.installation_id not in installation_tokens:
            logger.warning(f'Skipping repo {repo.id}: no token for installation {repo.installation_id}')
            continue
        tasks.append(
            asyncio.create_task(github.unarchive_github_repo(installation_tokens[repo.installation_id], repo.id)))

    for task in tqdm(tasks, desc='Unarchiving repos'):
        await task
    logger.info('Unarchived %d repos', len(repos))

    save_repos_tsv(repos)


if __name__ == '__main__':
    asyncio.run(main())
