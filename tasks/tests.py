from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from tasks.models import Task

User = get_user_model()

class TaskAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="SuperSecret123")
        self.admin = User.objects.create_user(username="admin", password="AdminPass123", role="admin")
        # JWT tokens
        resp = self.client.post(reverse("token_obtain_pair"), {"username": "alice", "password": "SuperSecret123"})
        self.access = resp.data["access"]

    def auth(self, token=None):
        token = token or self.access
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_public_can_list_and_retrieve(self):
        t = Task.objects.create(owner=self.user, title="Read", description="", completed=False)
        r = self.client.get("/api/tasks/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        r = self.client.get(f"/api/tasks/{t.id}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_create_requires_auth(self):
        r = self.client.post("/api/tasks/", {"title": "Write", "description": "…"})
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

        self.auth()
        r = self.client.post("/api/tasks/", {"title": "Write", "description": "…"})
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data["owner"], self.user.id)

    def test_owner_can_update_delete(self):
        self.auth()
        r = self.client.post("/api/tasks/", {"title": "Mine", "description": ""})
        task_id = r.data["id"]

        r2 = self.client.put(f"/api/tasks/{task_id}/", {"title": "Mine updated", "description": "", "completed": True})
        self.assertEqual(r2.status_code, status.HTTP_200_OK)

        r3 = self.client.delete(f"/api/tasks/{task_id}/")
        self.assertEqual(r3.status_code, status.HTTP_204_NO_CONTENT)

    def test_non_owner_cannot_modify(self):
        # Create as alice
        self.auth()
        task = self.client.post("/api/tasks/", {"title": "Alice Task", "description": ""}).data
        self.client.credentials() 

        # Try modify as new user (bob)
        bob = User.objects.create_user(username="bob", password="BobPass123")
        token_bob = self.client.post(reverse("token_obtain_pair"), {"username": "bob", "password": "BobPass123"}).data["access"]
        self.auth(token_bob)

        r = self.client.put(f"/api/tasks/{task['id']}/", {"title": "Hacked", "description": ""})
        self.assertIn(r.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_admin_can_modify(self):
        admin_user = User.objects.create_superuser(
            username="azadsinghal",
            email="azadsingha@example.com",
            password="azadsinghal"
        )
        task = Task.objects.create(title="Test Task", description="desc", owner=self.user)

        self.client.force_authenticate(user=admin_user) 

        r = self.client.put(
            f"/api/tasks/{task.id}/",
            {"title": "Updated Task", "description": "Updated desc"}
        )

        self.assertEqual(r.status_code, status.HTTP_200_OK)


    def test_filter_and_pagination(self):
        self.auth()
        for i in range(15):
            Task.objects.create(owner=self.user, title=f"T{i}", completed=(i % 2 == 0))
        r = self.client.get("/api/tasks/?page=2")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        r2 = self.client.get("/api/tasks/?completed=true")
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.assertTrue(all(item["completed"] for item in r2.data["results"]))
