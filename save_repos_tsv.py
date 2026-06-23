import asyncio
import csv

from env import POSTGRES_URL
from ht_web import Repo, get_repos


def save_repos_tsv(repos: list[Repo]):
    dict_repos = [repo.to_json() for repo in repos]
    with open('repos.tsv', 'w', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=dict_repos[0].keys(), delimiter='\t')
        writer.writeheader()
        writer.writerows(dict_repos)


async def main():
    repos = await get_repos(POSTGRES_URL)
    save_repos_tsv(repos)


if __name__ == '__main__':
    asyncio.run(main())
