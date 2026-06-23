from dataclasses import dataclass
from datetime import datetime

import asyncpg

import github
from env import GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH


@dataclass
class Repo:
    id: int
    team_id: str
    team_name: str
    project_name: str
    installation_id: int
    url: str
    last_accepted_commit: datetime
    last_accepted_commit_date: datetime
    last_accepted_commit_received_at: datetime
    last_accepted_push_at: datetime

    @property
    def unregulated_commits_diff_url(self):
        if self.last_accepted_commit is None:
            return None
        return f'{self.url}/compare/{self.last_accepted_commit}...HEAD'

    @property
    def unregulated_commits_formula(self):
        if self.last_accepted_commit is None:
            return None
        return f'=HYPERLINK("{self.unregulated_commits_diff_url}"; "DIFF")'

    async def get_github_data(self):
        app_jwt = github.generate_github_app_jwt(GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH)
        installation_token = await github.get_github_installation_token(app_jwt, self.installation_id)
        repo = await github.get_github_repo(installation_token, self.id)
        return repo

    def to_json(self):
        return {
            'team_id': self.team_id,
            'team_name': self.team_name,
            'project_name': self.project_name,
            'url': self.url,
            'last_accepted_commit': self.last_accepted_commit,
            'last_accepted_commit_date': self.last_accepted_commit_date,
            'last_accepted_commit_received_at': self.last_accepted_commit_received_at,
            'last_accepted_push_at': self.last_accepted_push_at,
            'unregulated_commits_diff': self.unregulated_commits_formula,
        }

    async def to_checker_json(self):
        return {
            'team_url': f'http://hacktues.bg/teams/{self.team_id}',
            'project_name': self.project_name,
            'url': self.url,
            'last_accepted_commit': self.last_accepted_commit,
            'last_accepted_commit_date': self.last_accepted_commit_date,
            'last_accepted_commit_received_at': self.last_accepted_commit_received_at,
            'last_accepted_push_at': self.last_accepted_push_at,
            'unregulated_commits_diff': self.unregulated_commits_formula
    }


async def get_repos(postgres_url: str) -> list[Repo]:
    conn = await asyncpg.connect(postgres_url)
    rows = await conn.fetch('select github_id as id, '
                            '                    t.id as team_id, '
                            '                    t.name as team_name, '
                            '                    p.name as project_name, '
                            '                    gi.app_installation_id as installation_id, '
                            '                    url, '
                            '                    last_accepted_commit, '
                            '                    last_accepted_commit_date, '
                            '                    last_accepted_commit_received_at, '
                            '                    last_accepted_push_at '
                            'from github_repos gr '
                            'left join public.projects p on p.id = gr.project_id '
                            'left join public.teams t on t.id = p.team_id '
                            'left join public.github_installations gi on gi.id = gr.installation_id '
                            'where not gr.is_suspended')
    await conn.close()
    return [Repo(**row) for row in rows]
