"""Checks all ten projects on a pretend AWS:  python -m unittest"""
import contextlib
import io
import json
import os
import unittest
from unittest import mock

import boto3
from moto import mock_aws

import try_projects as practice


class Projects(unittest.TestCase):
    def setUp(self):
        aws = mock_aws()
        aws.start()
        self.addCleanup(aws.stop)
        environment = mock.patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)

    def shown(self, number):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            practice.ALL[number - 1]()
        return out.getvalue()

    def test_every_project_runs(self):
        for number, words in enumerate(["X-Amz-", "Charge the headsets\n- Book", "333.34", "text/html", "my street.jpg", "['A1', 'A2']. Back to the queue: ['2']",
                                        "'sent': 2", "three days", "₹240", "429"], 1):
            with self.subTest(number), mock_aws():
                self.assertIn(words, self.shown(number))

    def test_notes_stay_with_their_owner(self):
        self.assertNotIn("private", self.shown(2))

    def test_api_refuses_bad_numbers(self):
        split = practice.load("03_first_api").handler
        for query in [None, {}, {"total": "NaN", "people": "2"}, {"total": "Infinity", "people": "2"}, {"total": "5", "people": "0"}, {"total": "-5", "people": "2"}, {"total": "5", "people": "x"}]:
            self.assertEqual(split({"queryStringParameters": query}, None)["statusCode"], 400, query)

    def test_agent_needs_a_yes_and_real_stock(self):
        shop = practice.load("09_agent")
        model = practice.PracticeModel(("place_order", {"item": "blue notebook", "count": 2}), "Stopped.")
        shop.agent(model, "Buy", lambda *_: False)
        self.assertIn("said no", json.dumps(model.seen[1]["messages"]))
        self.assertIn("error", shop.place_order("blue notebook", 99))
        self.assertIn("error", shop.use({"name": "delete_shop", "input": {}}, lambda *_: True))
        loop = practice.PracticeModel(*[("check_stock", {"item": "red pen"})] * 20)
        self.assertIn("too many steps", shop.agent(loop, "Loop", lambda *_: True))
        self.assertEqual(len(loop.seen), shop.LIMIT)

    def test_help_desk(self):
        desk = practice.load("10_help_desk")
        self.assertIsNone(desk.ask(practice.PracticeModel("Probably Tuesday."), "?")["source"])
        page = desk.handler({"requestContext": {"http": {"method": "GET"}}}, None)
        self.assertIn("Ask the", page["body"])
        for body in ["", "[]", '{"question": 4}', '{"question": "a"}']:
            self.assertEqual(desk.handler({"requestContext": {"http": {"method": "POST"}}, "body": body}, None)["statusCode"], 400)


if __name__ == "__main__":
    unittest.main()
