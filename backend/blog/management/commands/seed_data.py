from django.core.management.base import BaseCommand
from blog.models import User, Post


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Create users
        users_data = [
            {
                'name': 'John Doe',
                'email': 'john@example.com',
                'password': 'password123',
                'bio': 'Tech enthusiast and software developer passionate about building great products.'
            },
            {
                'name': 'Sarah Johnson',
                'email': 'sarah@example.com',
                'password': 'password123',
                'bio': 'Travel blogger exploring the world one destination at a time.'
            },
            {
                'name': 'Mike Chen',
                'email': 'mike@example.com',
                'password': 'password123',
                'bio': 'Food critic and culinary explorer. Always looking for the next great meal.'
            },
            {
                'name': 'Emma Wilson',
                'email': 'emma@example.com',
                'password': 'password123',
                'bio': 'Lifestyle blogger sharing tips on wellness, mindfulness, and personal growth.'
            }
        ]

        created_users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'name': user_data['name'],
                    'password': user_data['password'],  # Legacy demo fixture; upgraded on successful login
                    'bio': user_data['bio']
                }
            )
            if created:
                created_users.append(user)
                self.stdout.write(f'Created user: {user.email}')
            else:
                created_users.append(user)
                self.stdout.write(f'User already exists: {user.email}')

        # Create posts
        posts_data = [
            # John's posts
            {
                'title': 'Getting Started with React Hooks',
                'content': '''React Hooks have revolutionized the way we write React components. In this comprehensive guide, we'll explore the most commonly used hooks and how they can simplify your code.

## useState Hook

The useState hook is the most fundamental hook in React. It allows you to add state to functional components. Here's a simple example:

```
const [count, setCount] = useState(0);
```

## useEffect Hook

The useEffect hook lets you perform side effects in functional components. It serves the same purpose as componentDidMount, componentDidUpdate, and componentWillUnmount combined.

## Custom Hooks

One of the best features of hooks is the ability to create custom hooks. This allows you to extract component logic into reusable functions.

### Best Practices

1. Only call hooks at the top level
2. Only call hooks from React functions
3. Name custom hooks with "use" prefix

Hooks have made React code more readable and maintainable. Give them a try in your next project!''',
                'excerpt': 'Discover how React Hooks revolutionize component development, simplifying state management and lifecycle methods.',
                'category': 'Technology',
                'tags': ['React', 'JavaScript', 'Web Development', 'Hooks'],
                'readTime': 8,
                'author': created_users[0]
            },
            {
                'title': 'The Future of Web Development',
                'content': '''As we move through 2025, the web development landscape continues to evolve at a rapid pace. Let's explore the key trends shaping the future of our industry.

## AI-Powered Development

Artificial Intelligence is no longer just a buzzword. AI-powered tools are becoming essential in every developer's toolkit, from code completion to automated testing.

## WebAssembly Goes Mainstream

WebAssembly has finally reached mainstream adoption. More and more applications are using WASM to achieve near-native performance in the browser.

## The Rise of Edge Computing

Edge computing is changing how we think about application architecture. By processing data closer to the user, we can achieve unprecedented performance improvements.

## Serverless Evolution

Serverless architecture has matured significantly. The tooling has improved, cold starts are less of an issue, and more companies are adopting serverless-first strategies.

## Environmental Consciousness

Green web development is becoming a priority. Developers are now considering the carbon footprint of their applications and optimizing for energy efficiency.

The future is exciting, and there's never been a better time to be a web developer!''',
                'excerpt': 'Explore emerging trends shaping web development in 2025, from AI tools to WebAssembly and edge computing.',
                'category': 'Technology',
                'tags': ['Web Development', 'AI', 'Future Tech', 'WebAssembly'],
                'readTime': 10,
                'author': created_users[0]
            },
            # Sarah's posts
            {
                'title': 'Hidden Gems of Southeast Asia',
                'content': '''Beyond the popular tourist destinations, Southeast Asia is full of hidden gems waiting to be discovered. Here are my favorite off-the-beaten-path locations.

## Kampot, Cambodia

This riverside town is known for its pepper farms and colonial architecture. The laid-back atmosphere makes it perfect for a relaxing getaway.

## Luang Prabang, Laos

A UNESCO World Heritage site that has managed to maintain its charm despite increasing tourism. Wake up early to witness the daily alms giving ceremony.

## Pai, Thailand

Nestled in the mountains of Northern Thailand, Pai offers stunning natural beauty, hot springs, and a vibrant backpacker scene.

## El Nido, Philippines

While becoming more popular, El Nido still feels like a paradise. The limestone cliffs and crystal-clear waters are absolutely breathtaking.

## Hoi An, Vietnam

This ancient town is a photographer's dream. The lantern-lit streets at night create a magical atmosphere.

Pack your bags and explore these amazing destinations before they become too crowded!''',
                'excerpt': 'Explore hidden gems of Southeast Asia including ancient towns, mountain villages, and pristine islands perfect for authentic travel experiences.',
                'category': 'Travel',
                'tags': ['Travel', 'Southeast Asia', 'Adventure', 'Backpacking'],
                'readTime': 7,
                'author': created_users[1]
            },
            # Mike's posts
            {
                'title': 'The Art of Perfect Pasta',
                'content': '''Making perfect pasta is both an art and a science. After years of experimentation, here's what I've learned.

## Choose Quality Ingredients

Start with high-quality pasta. Fresh pasta has a different texture than dried, but both can be excellent when used appropriately.

## Salt Your Water Properly

The water should be "as salty as the sea." This is your only chance to season the pasta itself, so don't be shy with the salt.

## Save That Pasta Water

The starchy pasta water is liquid gold. It helps emulsify your sauce and brings everything together.

## Al Dente is the Goal

Pasta should be cooked until it's tender but still has a slight bite. Overcooked pasta is mushy and unpleasant.

## Finish in the Sauce

Never rinse your pasta! Transfer it directly to the sauce and finish cooking it there for a minute or two.

## Classic Recipes to Master

- Cacio e Pepe: Just cheese, pepper, and pasta water
- Carbonara: Eggs, guanciale, pecorino, and black pepper
- Aglio e Olio: Garlic, olive oil, and chili flakes

Practice these classics, and you'll understand the fundamentals of great pasta cooking!''',
                'excerpt': 'Master restaurant-quality pasta techniques from selecting ingredients to achieving perfect al dente texture and classic Italian sauces.',
                'category': 'Food',
                'tags': ['Cooking', 'Italian Cuisine', 'Pasta', 'Recipes'],
                'readTime': 9,
                'author': created_users[2]
            },
            # Emma's posts
            {
                'title': 'Mindfulness in the Digital Age',
                'content': '''In our hyperconnected world, finding moments of peace and presence has become more important than ever.

## The Problem with Always Being "On"

Constant connectivity has blurred the boundaries between work and personal life. We're expected to respond immediately, stay updated, and always be available.

## What is Mindfulness?

Mindfulness is the practice of being present in the moment without judgment. It's about awareness and acceptance of your current experience.

## Practical Mindfulness Techniques

### Digital Detox
Set aside time each day to disconnect from devices. Start with just 30 minutes and gradually increase.

### Mindful Morning Routine
Begin your day without immediately checking your phone. Take time to breathe, stretch, and set intentions.

### The 5-4-3-2-1 Technique
When feeling overwhelmed, notice:
- 5 things you can see
- 4 things you can touch
- 3 things you can hear
- 2 things you can smell
- 1 thing you can taste

### Mindful Breathing
Take 5 minutes to focus solely on your breath. When your mind wanders (and it will), gently bring your attention back.

## Building the Habit

Start small. Even 2 minutes of mindfulness practice daily is better than an hour once a week. Consistency matters more than duration.

Finding balance in our digital age isn't easy, but it's essential for our wellbeing.''',
                'excerpt': 'Discover practical mindfulness techniques for the digital age, including digital detox strategies and mindful breathing exercises.',
                'category': 'Lifestyle',
                'tags': ['Mindfulness', 'Wellness', 'Mental Health', 'Digital Detox'],
                'readTime': 7,
                'author': created_users[3]
            }
        ]

        for post_data in posts_data:
            post, created = Post.objects.get_or_create(
                title=post_data['title'],
                author=post_data['author'],
                defaults={
                    'content': post_data['content'],
                    'excerpt': post_data['excerpt'],
                    'category': post_data['category'],
                    'tags': post_data['tags'],
                    'readTime': post_data['readTime']
                }
            )
            if created:
                self.stdout.write(f'Created post: {post.title}')
            else:
                self.stdout.write(f'Post already exists: {post.title}')

        self.stdout.write(
            self.style.SUCCESS('Successfully seeded database!')
        )
