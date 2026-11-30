from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.learners.models import EducatorLearnerRelationship, LearnerProfile

User = get_user_model()


class LearnerAccessControlTests(APITestCase):
    def setUp(self):
        self.guardian = User.objects.create_user(
            username="guardian_1",
            email="g1@example.com",
            password="StrongPassword123!",
            role="guardian",
        )
        self.other_guardian = User.objects.create_user(
            username="guardian_2",
            email="g2@example.com",
            password="StrongPassword123!",
            role="guardian",
        )
        self.educator = User.objects.create_user(
            username="educator_1",
            email="ed1@example.com",
            password="StrongPassword123!",
            role="educator",
        )

    def test_guardian_can_create_linked_learner_without_email_and_other_guardian_is_blocked(self):
        self.client.post(
            reverse("auth-login"),
            {"username": "guardian_1", "password": "StrongPassword123!"},
            format="json",
        )

        create_res = self.client.post(
            reverse("learner-list-create"),
            {
                "username": "child_leo",
                "password": "ChildPassword123!",
                "display_name": "Leo",
                "birth_year": 2016,
                "learning_level": "early_reader",
                "preferred_reading_language": "en",
                "relationship_type": "parent",
                "guardian_consent_given": True,
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        learner_id = create_res.json()["id"]

        # Linked guardian can view
        list_res = self.client.get(reverse("learner-list-create"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.json()["count"], 1)

        # Unrelated guardian cannot view
        self.client.post(reverse("auth-logout"))
        self.client.post(
            reverse("auth-login"),
            {"username": "guardian_2", "password": "StrongPassword123!"},
            format="json",
        )
        detail_res = self.client.get(
            reverse("learner-detail", kwargs={"pk": learner_id})
        )
        self.assertEqual(detail_res.status_code, status.HTTP_403_FORBIDDEN)

        # Linked educator can view
        profile = LearnerProfile.objects.get(pk=learner_id)
        EducatorLearnerRelationship.objects.create(
            educator=self.educator, learner=profile, is_active=True
        )
        self.client.post(reverse("auth-logout"))
        self.client.post(
            reverse("auth-login"),
            {"username": "educator_1", "password": "StrongPassword123!"},
            format="json",
        )
        ed_detail = self.client.get(
            reverse("learner-detail", kwargs={"pk": learner_id})
        )
        self.assertEqual(ed_detail.status_code, status.HTTP_200_OK)
