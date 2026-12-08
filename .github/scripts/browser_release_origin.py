"""Bind the npm workflow to an authorized request at the same main SHA."""
import json
import os
import re
import sys

REPOSITORY = 'nuxtjp/contact-form'
REQUEST_WORKFLOW = '.github/workflows/request-npm-release.yml'
MAINTAINER = 'coela-oss'


def verify_request(run, env):
    sha = env['GITHUB_SHA']
    if not re.fullmatch('[a-f0-9]{40}', sha) or env['REQUEST_SHA'] != sha:
        raise ValueError('The tag and requested commit must match exactly')
    if not re.fullmatch('[0-9]+', env['REQUEST_RUN']) or str(run['id']) != env['REQUEST_RUN']:
        raise ValueError('The request ID must match the GitHub run')
    if (
        run['repository']['full_name'] != REPOSITORY
        or run['head_repository']['full_name'] != REPOSITORY
        or run['head_branch'] != 'main'
        or run['head_sha'] != sha
        or run['path'].split('@', 1)[0] != REQUEST_WORKFLOW
        or run['event'] != 'workflow_dispatch'
        or run['run_attempt'] != 1
        or run['actor']['login'] != MAINTAINER
        or run['triggering_actor']['login'] != MAINTAINER
    ):
        raise ValueError('Expected the first protected main run of the request workflow')
    if (run['status'], run['conclusion']) not in {('in_progress', None), ('completed', 'success')}:
        raise ValueError('The release request is not in progress or successful')


if __name__ == '__main__':
    verify_request(json.load(sys.stdin), os.environ)
