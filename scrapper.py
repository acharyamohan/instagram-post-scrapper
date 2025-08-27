import time
import pickle
import random
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import instaloader

def login_instagram_with_selenium():
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")

    chromedriver_path = r"D:\Aaltu Faaltu\InstaLoader\chromedriver-win64\chromedriver.exe"
    service = Service(chromedriver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        driver.get("https://www.instagram.com/accounts/login/")
        wait = WebDriverWait(driver, 10)
        
        username_field = wait.until(EC.presence_of_element_located((By.NAME, 'username')))
        time.sleep(random.uniform(2, 4))

        username = 'tripixel8'
        password = 'Andrewtate@3'

        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        time.sleep(random.uniform(1, 2))
        
        password_field = driver.find_element(By.NAME, 'password')
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        time.sleep(random.uniform(1, 2))
        password_field.send_keys(Keys.RETURN)
        time.sleep(random.uniform(8, 12))
        
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[aria-label="Home"]')))
            print("Login successful!")
        except:
            print("Login may have failed or requires additional verification")
        
        # Save cookies in a format that works better with instaloader
        cookies = driver.get_cookies()
        cookie_dict = {}
        for cookie in cookies:
            cookie_dict[cookie['name']] = cookie['value']
        
        with open("cookies.pkl", "wb") as f:
            pickle.dump(cookie_dict, f)
        print("Cookies saved.")
        
        time.sleep(random.uniform(5, 10))

    except Exception as e:
        print(f"Error during login: {e}")
    finally:
        driver.quit()

def scrape_instagram_content_with_instaloader():
    try:
        L = instaloader.Instaloader(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            request_timeout=60,
            max_connection_attempts=3,
            sleep=True,
            quiet=False
        )

        # Load and apply cookies properly
        try:
            with open("cookies.pkl", "rb") as f:
                cookie_dict = pickle.load(f)
            
            # Apply cookies to the session
            for name, value in cookie_dict.items():
                L.context._session.cookies.set(name, value, domain='.instagram.com')
            
            print("Cookies loaded successfully")
            
        except Exception as e:
            print(f"Error loading cookies: {e}")
            return

        try:
            profile_name = "michaelmeusburger"
            print(f"Attempting to access profile: {profile_name}")
            
            time.sleep(random.uniform(2, 5))
            profile = instaloader.Profile.from_username(L.context, profile_name)
            print(f"Successfully accessed profile: {profile.username}")
            print(f"Profile has {profile.mediacount} posts")
            
            # 1. Download profile picture
            print("Downloading profile picture...")
            L.download_profile(profile_name, profile_pic_only=True)
            print("Profile picture downloaded successfully!")
            
            time.sleep(random.uniform(3, 7))
            
            # 2. Download stories
            print(f"Checking for stories from {profile_name}...")
            try:
                stories = L.get_stories(userids=[profile.userid])
                story_count = 0
                for story in stories:
                    for item in story.get_items():
                        try:
                            print(f"Downloading story item {story_count + 1}...")
                            L.download_storyitem(item, target=profile_name)
                            story_count += 1
                            time.sleep(random.uniform(2, 5))
                        except Exception as story_item_error:
                            print(f"Error downloading story item: {story_item_error}")
                            continue
                
                if story_count > 0:
                    print(f"Successfully downloaded {story_count} story items!")
                else:
                    print("No current stories available.")
                    
            except Exception as stories_error:
                print(f"Error accessing stories: {stories_error}")
            
            time.sleep(random.uniform(3, 7))
            
            # 3. Download highlights (fixed method)
            print("Checking for highlight reels...")
            try:
                highlights = profile.get_highlights()  # Correct method name
                highlight_count = 0
                
                for highlight in highlights:
                    try:
                        print(f"Downloading highlight: {highlight.title}")
                        for item in highlight.get_items():
                            L.download_storyitem(item, target=f"{profile_name}_highlights")
                            highlight_count += 1
                            time.sleep(random.uniform(2, 5))
                    except Exception as highlight_error:
                        print(f"Error downloading highlight '{highlight.title}': {highlight_error}")
                        continue
                
                if highlight_count > 0:
                    print(f"Successfully downloaded {highlight_count} highlight items!")
                else:
                    print("No highlight reels found or accessible.")
                    
            except Exception as highlights_error:
                print(f"Error accessing highlights: {highlights_error}")
            
            time.sleep(random.uniform(3, 7))
            
            # 4. Download 10 latest posts
            print("Downloading 10 latest posts...")
            try:
                posts = profile.get_posts()
                post_count = 0
                
                for post in posts:
                    if post_count >= 10:  # Limit to 10 posts
                        break
                    try:
                        print(f"Downloading post {post_count + 1}/10...")
                        L.download_post(post, target=profile_name)
                        post_count += 1
                        time.sleep(random.uniform(5, 10))  # Longer delay between posts
                    except Exception as post_error:
                        print(f"Error downloading post: {post_error}")
                        continue
                
                print(f"Successfully downloaded {post_count} posts!")
                
            except Exception as posts_error:
                print(f"Error downloading posts: {posts_error}")
            
            print(f"Completed all downloads for {profile_name}")
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"Profile {profile_name} does not exist")
        except instaloader.exceptions.LoginRequiredException:
            print("Login required - cookies may have expired. Try running the login step again.")
        except Exception as profile_error:
            print(f"Error accessing profile: {profile_error}")
        
    except FileNotFoundError:
        print("Cookies file not found. Please run the login function first.")
    except Exception as e:
        print(f"Error during scraping: {e}")

# Alternative method using direct login with instaloader
def scrape_with_direct_login():
    """Alternative method that logs in directly with instaloader"""
    try:
        L = instaloader.Instaloader(
            sleep=True,
            quiet=False,
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36'
        )
        
        # Direct login
        username = 'tripixel8'
        password = 'Andrewtate@3'
        
        print("Attempting direct login with instaloader...")
        L.login(username, password)
        print("Login successful!")
        
        # Save session
        L.save_session_to_file(username)
        print("Session saved!")
        
        # Now scrape content
        profile_name = "michaelmeusburger"
        profile = instaloader.Profile.from_username(L.context, profile_name)
        
        # Download profile pic
        L.download_profile(profile_name, profile_pic_only=True)
        
        # Download stories
        try:
            stories = L.get_stories(userids=[profile.userid])
            for story in stories:
                for item in story.get_items():
                    L.download_storyitem(item, target=profile_name)
                    time.sleep(2)
        except Exception as e:
            print(f"Stories error: {e}")
        
        # Download 10 latest posts
        posts = profile.get_posts()
        for i, post in enumerate(posts):
            if i >= 10:
                break
            L.download_post(post, target=profile_name)
            time.sleep(5)
            
        print("Direct login method completed!")
        
    except Exception as e:
        print(f"Direct login error: {e}")

if __name__ == "__main__":
    print("Starting Instagram scraper...")
    
    # Try the cookie-based method first
    print("Method 1: Using Selenium cookies...")
    login_instagram_with_selenium()
    time.sleep(random.uniform(10, 20))
    scrape_instagram_content_with_instaloader()
    
    # If that fails, you can try the direct login method
    # Uncomment the lines below to try direct login as backup
    # print("\nMethod 2: Direct login (backup)...")
    # scrape_with_direct_login()
    
    print("Script completed.")