import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.core.management import call_command

from .models import Post

User = get_user_model()


def seed_database():
    """Seed the database with initial data"""
    call_command('seed_data')


def get_user_id():
    """Get user ID by email"""
    user = User.objects.get(email='john@example.com')
    return str(user.id)


@pytest.fixture
def api_client():
    """Fixture for API client"""
    seed_database()
    client = APIClient()
    client.force_authenticate(user=User.objects.get(email='john@example.com'))
    return client


@pytest.fixture
def user_id():
    """Fixture for user ID"""
    seed_database()
    yield get_user_id()
    seed_database()


@pytest.mark.django_db
@pytest.mark.timeout(30)
def test_create_post_with_expected_response_structure_and_values(api_client, user_id):
    """should create a post with expected response structure and values"""
    post_data = {
        'title': 'Test Blog Post',
        'content': 'This is a test blog post content with some sample text for testing purposes.',
        'excerpt': 'This is a test excerpt',
        'category': 'Technology',
        'tags': ['test', 'blog', 'sample'],
        'readTime': 5
    }

    response = api_client.post(
        '/api/posts/',
        post_data,
        format='json',
        HTTP_X_USER_ID=user_id
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert 'message' in response.data
    assert response.data['message'] == 'Post created successfully'
    assert 'post' in response.data

    post = response.data['post']

    assert post['title'] == post_data['title']
    assert post['content'] == post_data['content']
    assert post['excerpt'] == post_data['excerpt']
    assert post['category'] == post_data['category']
    assert post['tags'] == post_data['tags']
    assert post['readTime'] == post_data['readTime']
    assert post['published'] == True
    assert 'author' in post

    assert post['author']['_id'] == user_id
    assert post['author']['name'] == 'John Doe'
    assert post['author']['email'] == 'john@example.com'
    assert 'bio' in post['author']


@pytest.mark.django_db
@pytest.mark.timeout(30)
def test_save_created_post_to_database(api_client, user_id):
    """should save the created post to the database"""
    post_data = {
        'title': 'Test Blog Post 2',
        'content': 'This is a test blog post content with different sample text for testing purposes.',
        'excerpt': 'This is another test excerpt',
        'category': 'Travel',
        'tags': ['testing', 'blogs', 'sample'],
        'readTime': 3
    }

    create_response = api_client.post(
        '/api/posts/',
        post_data,
        format='json',
        HTTP_X_USER_ID=user_id
    )

    assert create_response.status_code == status.HTTP_201_CREATED
    created_post_id = create_response.data['post']['_id']
    saved_post = Post.objects.get(id=created_post_id)

    assert saved_post is not None
    assert saved_post.title == post_data['title']
    assert saved_post.content == post_data['content']
    assert saved_post.excerpt == post_data['excerpt']
    assert saved_post.category == post_data['category']
    assert saved_post.tags == post_data['tags']
    assert saved_post.readTime == post_data['readTime']
    assert saved_post.published == True
    assert saved_post.author is not None

    user_posts_response = api_client.get(
        '/api/posts/my-posts/',
        HTTP_X_USER_ID=user_id
    )

    assert user_posts_response.status_code == status.HTTP_200_OK
    assert 'posts' in user_posts_response.data
    assert isinstance(user_posts_response.data['posts'], list)

    found_post = None
    for post in user_posts_response.data['posts']:
        if post['_id'] == created_post_id:
            found_post = post
            break

    assert found_post is not None
    assert found_post['title'] == post_data['title']

@pytest.mark.django_db
def test_anonymous_cannot_create_post():
    client=APIClient()
    response=client.post('/api/posts/',{'title':'No auth','content':'body','category':'Technology'},format='json')
    assert response.status_code == 401

@pytest.mark.django_db
def test_like_comment_and_notification(api_client,user_id):
    post=Post.objects.create(title='Social test',content='Body',excerpt='Body',category='Technology',author=User.objects.get(id=user_id))
    liked=api_client.post(f'/api/posts/{post.id}/like/')
    assert liked.status_code==200 and liked.data['liked'] is True
    unliked=api_client.delete(f'/api/posts/{post.id}/like/')
    assert unliked.status_code==200 and unliked.data['liked'] is False
    comment=api_client.post(f'/api/posts/{post.id}/comments/',{'content':'Nice post'},format='json')
    assert comment.status_code==201

@pytest.mark.django_db
def test_signup_does_not_allow_privilege_escalation():
    client=APIClient()
    response=client.post('/api/auth/register/',{'name':'Regular','email':'regular@example.com','password':'A-secure-password-91','is_staff':True,'is_superuser':True},format='json')
    assert response.status_code==201
    user=User.objects.get(email='regular@example.com')
    assert not user.is_staff and not user.is_superuser

@pytest.mark.django_db
def test_login_returns_jwt_pair():
    seed_database()
    client=APIClient()
    response=client.post('/api/auth/login/',{'email':'john@example.com','password':'password123'},format='json')
    assert response.status_code==200
    assert response.data['tokens']['access'] and response.data['tokens']['refresh']

@pytest.mark.django_db
def test_follow_creates_notification(api_client,user_id):
    seed_database()
    follower=User.objects.get(id=user_id)
    target=User.objects.get(email='sarah@example.com')
    response=api_client.post(f'/api/users/{target.id}/follow/')
    assert response.status_code==200 and response.data['following'] is True
    api_client.force_authenticate(user=target)
    notifications=api_client.get('/api/notifications/')
    assert notifications.status_code==200
    assert any(n['kind']=='follow' for n in notifications.data['notifications'])

@pytest.mark.django_db
def test_non_staff_cannot_open_admin_dashboard(api_client):
    response=api_client.get('/api/admin/dashboard/')
    assert response.status_code==403
