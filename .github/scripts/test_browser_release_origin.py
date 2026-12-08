import copy
import unittest

from browser_release_origin import verify_request


class BrowserReleaseOriginTests(unittest.TestCase):
    def setUp(self):
        sha = 'a' * 40
        self.env = {'GITHUB_SHA': sha, 'REQUEST_SHA': sha, 'REQUEST_RUN': '123'}
        self.run_record = {
            'id': 123,
            'repository': {'full_name': 'nuxtjp/contact-form'},
            'head_repository': {'full_name': 'nuxtjp/contact-form'},
            'head_branch': 'main',
            'head_sha': sha,
            'path': '.github/workflows/request-npm-release.yml',
            'event': 'workflow_dispatch',
            'run_attempt': 1,
            'actor': {'login': 'coela-oss'},
            'triggering_actor': {'login': 'coela-oss'},
            'status': 'in_progress',
            'conclusion': None,
        }

    def test_accept_in_progress_or_successful_request(self):
        verify_request(self.run_record, self.env)
        verify_request({**self.run_record, 'status': 'completed', 'conclusion': 'success'}, self.env)

    def test_reject_mismatched_tag_or_request_id(self):
        for env in ({'REQUEST_SHA': 'b' * 40}, {'REQUEST_RUN': '999'}, {'REQUEST_RUN': '../123'}):
            with self.subTest(env=env), self.assertRaises(ValueError):
                verify_request(self.run_record, {**self.env, **env})

    def test_reject_unauthorized_request(self):
        cases = {
            'head_branch': 'feature',
            'head_sha': 'b' * 40,
            'path': '.github/workflows/browser-approval-probe.yml',
            'event': 'push',
            'run_attempt': 2,
            'actor': {'login': 'github-actions[bot]'},
            'triggering_actor': {'login': 'other'},
            'head_repository': {'full_name': 'other/contact-form'},
            'repository': {'full_name': 'other/contact-form'},
        }
        for key, value in cases.items():
            with self.subTest(field=key), self.assertRaises(ValueError):
                run = copy.deepcopy(self.run_record)
                run[key] = value
                verify_request(run, self.env)

    def test_reject_failed_request(self):
        with self.assertRaises(ValueError):
            verify_request({**self.run_record, 'status': 'completed', 'conclusion': 'failure'}, self.env)
