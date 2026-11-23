import secrets

from django.contrib.auth.models import User
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from base.models import HomePage


PASSWORD = secrets.token_urlsafe()


class HomePageRenderTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        """
        Create the page tree and site once for all tests in this class.

        This runs ONCE before all tests, not before each test.
        All tests will share this setup, making tests faster.
        """
        cls.root = Page.get_first_root_node()

        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )

        cls.home = HomePage(
            title="Home",
            slug="test-home",
            hero_text="Welcome to our site",
            hero_cta="Get Started",
        )
        cls.home.body = [
            (
                "hero",
                {
                    "overlay": True,
                    "full_width": True,
                    "content": [
                        (
                            "header",
                            {
                                "text": "Welcome to our site",
                                "design": {},
                                "audience": {},
                            },
                        ),
                        (
                            "button",
                            {
                                "text": "Get Started",
                                "icon": "",
                                "icon_after": True,
                                "destination": [],
                                "design": {},
                                "audience": {},
                            },
                        ),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            ),
        ]
        cls.root.add_child(instance=cls.home)
        cls.home.save_revision().publish()

    def setUp(self):
        super().setUp()

        self.user = User.objects.create_superuser(
            username="testadmin", email="test@example.com", password=PASSWORD
        )
        self.client.login(username="testadmin", password=PASSWORD)

    def test_homepage_renders(self):
        response = self.client.get(self.home.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(response, "styled_page.html")

        self.assertContains(response, "Welcome to our site")
        self.assertContains(response, "Get Started")

    def test_can_create_another_homepage(self):
        home_page_data = nested_form_data(
            {
                "title": "Home",
                "slug": "test-home-2",
                "hero_text": "Welcome",
                "hero_cta": "Get Started",
                "body": streamfield([]),
                "page_background": streamfield([]),
                "page_design": streamfield([]),
                "main_design": streamfield([]),
                "context_bindings": streamfield([]),
                "audience": streamfield([]),
                "audience_denied_destination": streamfield([]),
                "audience_denied": "403",
            }
        )

        self.assertCanCreate(self.root, HomePage, home_page_data)
