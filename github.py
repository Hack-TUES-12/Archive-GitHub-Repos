import json
import time

import aiohttp
from jwt import jwk_from_pem, JWT

GITHUB_API_BASE_URL = 'https://api.github.com'


def generate_github_app_jwt(app_id, private_key_path):
    with open(private_key_path, 'rb') as private_key_file:
        signing_key = jwk_from_pem(private_key_file.read())
    jwt = JWT()
    payload = {
        'iat': int(time.time()),
        'exp': int(time.time()) + (10 * 60),
        'iss': app_id
    }
    return jwt.encode(payload, signing_key, alg='RS256')


def get_github_api_headers(bearer_token):
    return {
        'Authorization': f'Bearer {bearer_token}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28'
    }


async def get_github_installation_token(jwt, installation_id):
    async with aiohttp.ClientSession() as session:
        async with session.post(f'{GITHUB_API_BASE_URL}/app/installations/{installation_id}/access_tokens',
                                headers=get_github_api_headers(jwt)) as response:
            response.raise_for_status()
            token = await response.json()
            return token['token']


async def get_github_repo(installation_access_token, repo_id):
    async with aiohttp.ClientSession() as session:
        async with session.get(f'{GITHUB_API_BASE_URL}/repositories/{repo_id}',
                               headers=get_github_api_headers(installation_access_token)) as response:
            repo = await response.json()
            return repo


async def get_public_github_repo(repo_url, app_jwt):
    # owner_repo = repo_url.split('/')[-2:].join('/')
    owner_repo = '/'.join(repo_url.split('/')[-2:])
    print(owner_repo)
    async with aiohttp.ClientSession() as session:
        async with session.get(f'{GITHUB_API_BASE_URL}/repos/{owner_repo}',
                               headers={
                                   'Authorization': f'Bearer {app_jwt}'
                               }) as response:
            response.raise_for_status()
            repo = await response.json()
            return repo


async def archive_github_repo(installation_access_token, repo_id):
    async with aiohttp.ClientSession() as session:
        async with session.patch(f'{GITHUB_API_BASE_URL}/repositories/{repo_id}',
                                 json={'archived': True},
                                 headers=get_github_api_headers(installation_access_token)) as response:
            if response.status != 200:
                return
                # raise ValueError(f'Failed to archive repo {repo_id}: {json.dumps(await response.json())}')
            repo = await response.json()
            # assert repo['archived'], f'Failed to unarchive repo {repo["full_name"]}'


async def unarchive_github_repo(installation_access_token, repo_id):
    async with aiohttp.ClientSession() as session:
        async with session.patch(f'{GITHUB_API_BASE_URL}/repositories/{repo_id}',
                                 json={'archived': False},
                                 headers=get_github_api_headers(installation_access_token)) as response:
            if response.status != 200:
                return
            repo = await response.json()
            # assert not repo['archived'], f'Failed to unarchive repo {repo["full_name"]}'
