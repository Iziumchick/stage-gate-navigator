"""Run alone: real HTTP, isolated SQLite, mock mail, no real invitations."""
import http.cookiejar
import os
import unittest
import urllib.request
from unittest.mock import patch

import integration_institutional_email as auth
from app.services import review_access


class ReviewTests(unittest.TestCase):
    setUpClass = classmethod(auth.InstitutionalEmailTests.setUpClass.__func__)
    tearDownClass = classmethod(auth.InstitutionalEmailTests.tearDownClass.__func__)
    setUp = auth.InstitutionalEmailTests.setUp
    call = auth.InstitutionalEmailTests.call
    register = auth.InstitutionalEmailTests.register
    verify = auth.InstitutionalEmailTests.verify
    code = auth.InstitutionalEmailTests.code

    def test_isolation(self):
        one='review-one@oth-regensburg.de'
        two='review-two@oth-regensburg.de'
        with patch.dict(os.environ, REVIEW_EMAILS=one):
            # Neither a variable nor a staff address alone grants any privilege.
            with self.assertRaises(RuntimeError):
                import app.review
            regular,_=self.verify(self.register('regular@oth-regensburg.de'))
            self.assertNotIn('review',regular)
            self.call('/programs/wi/catalog',status=403)
        with patch.object(review_access,'_invited',frozenset([one,two])):
            self.call('/auth/me',status=401)
            self.mail.reset_mock()
            self.register('other@oth-regensburg.de',403)
            self.register('test@st.oth-regensburg.de',403)
            self.mail.assert_not_called()
            for email in (one,two):
                self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
                ticket=self.register(email)
                self.call('/programs/wi/catalog',status=401)
                user,_=self.verify(ticket)
                self.assertTrue(user['review'])
                self.assertEqual(self.call('/auth/me')[0]['email'],email)
                self.call('/programs/wi/catalog')
                rows=self.call('/imports')[0]
                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0]['overall_credits'],91)
                self.call(f"/imports/{rows[0]['id']}/dashboard?start_term=WiSe%202024%2F25&term=WiSe%202026%2F27")
                if email==one:first=rows[0]['id']
                else:self.call(f'/imports/{first}/dashboard',status=404)
            with patch.object(review_access,'_invited',frozenset([one])):
                self.call('/programs/wi/catalog',status=401)
