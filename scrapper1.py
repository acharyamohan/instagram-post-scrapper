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
import os

def login_instagram_with_selenium():
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")
    # Add headless mode to avoid detection
    chrome_options.add_argument("--headless")

    chromedriver_path = r"D:\Aaltu Faaltu\InstaLoader\chromedriver-win64\chromedriver.exe"
    service = Service(chromedriver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        driver.get("https://www.instagram.com/accounts/login/")
        wait = WebDriverWait(driver, 15)
        
        # Wait for page to fully load
        time.sleep(random.uniform(5, 8))
        
        username_field = wait.until(EC.presence_of_element_located((By.NAME, 'username')))
        time.sleep(random.uniform(2, 4))

        username = 'tripixel8'
        password = 'Andrewtate@3'

        # Clear field first
        username_field.clear()
        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.1, 0.2))
        
        time.sleep(random.uniform(1, 2))
        
        password_field = driver.find_element(By.NAME, 'password')
        password_field.clear()
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.1, 0.2))
        
        time.sleep(random.uniform(2, 3))
        password_field.send_keys(Keys.RETURN)
        
        # Wait longer for login to complete
        time.sleep(random.uniform(15, 20))
        
        try:
            # Check multiple indicators of successful login
            success_indicators = [
                (By.CSS_SELECTOR, '[aria-label="Home"]'),
                (By.CSS_SELECTOR, 'a[href="/"]'),
                (By.XPATH, "//span[contains(text(), 'Search')]"),
                (By.CSS_SELECTOR, 'svg[aria-label="Home"]')
            ]
            
            login_successful = False
            for selector_type, selector in success_indicators:
                try:
                    wait.until(EC.presence_of_element_located((selector_type, selector)))
                    login_successful = True
                    break
                except:
                    continue
            
            if login_successful:
                print("Login successful!")
                
                # Navigate to a page to ensure session is active
                driver.get("https://www.instagram.com/")
                time.sleep(random.uniform(5, 8))
                
            else:
                print("Login verification failed - check for 2FA or other issues")
                
        except Exception as e:
            print(f"Login verification error: {e}")
        
        # Enhanced cookie saving with proper session data
        cookies = driver.get_cookies()
        
        # Save cookies in multiple formats for better compatibility
        cookie_dict = {}
        for cookie in cookies:
            cookie_dict[cookie['name']] = cookie['value']
        
        # Save cookie dictionary
        with open("cookies.pkl", "wb") as f:
            pickle.dump(cookie_dict, f)
        
        # Also save raw cookies for debugging
        with open("raw_cookies.pkl", "wb") as f:
            pickle.dump(cookies, f)
            
        print("Cookies saved successfully.")
        
        # Get additional session info
        local_storage = driver.execute_script("return window.localStorage;")
        session_storage = driver.execute_script("return window.sessionStorage;")
        
        with open("storage_data.pkl", "wb") as f:
            pickle.dump({
                'localStorage': local_storage,
                'sessionStorage': session_storage
            }, f)
        
        time.sleep(random.uniform(5, 10))

    except Exception as e:
        print(f"Error during login: {e}")
    finally:
        driver.quit()

def scrape_instagram_content_with_instaloader():
    try:
        # Enhanced instaloader configuration
        L = instaloader.Instaloader(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            request_timeout=120,
            max_connection_attempts=5,
            sleep=True,
            quiet=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=True,
            compress_json=False
        )

        # Load cookies with better error handling
        try:
            with open("cookies.pkl", "rb") as f:
                cookie_dict = pickle.load(f)
            
            # Apply cookies more carefully
            session = requests.Session()
            for name, value in cookie_dict.items():
                session.cookies.set(name, value, domain='.instagram.com', path='/')
            
            # Set the session in instaloader
            L.context._session = session
            
            # Verify authentication by testing a simple request
            try:
                # Test if we can access Instagram's main page
                response = L.context._session.get("https://www.instagram.com/", timeout=30)
                if "login" not in response.url.lower():
                    print("Cookies loaded and authenticated successfully")
                else:
                    print("Authentication failed - cookies may be expired")
                    return False
            except Exception as auth_test_error:
                print(f"Authentication test failed: {auth_test_error}")
                return False
            
        except Exception as e:
            print(f"Error loading cookies: {e}")
            return False

        try:
            profile_name = "michaelmeusburger"
            print(f"Attempting to access profile: {profile_name}")
            
            time.sleep(random.uniform(3, 6))
            profile = instaloader.Profile.from_username(L.context, profile_name)
            print(f"Successfully accessed profile: {profile.username}")
            print(f"Profile has {profile.mediacount} posts")
            
            # 1. Download profile picture
            print("Downloading profile picture...")
            try:
                L.download_profile(profile_name, profile_pic_only=True)
                print("Profile picture downloaded successfully!")
            except Exception as pp_error:
                print(f"Profile picture download error: {pp_error}")
            
            time.sleep(random.uniform(4, 8))
            
            # 2. Download stories with enhanced authentication
            print(f"Checking for stories from {profile_name}...")
            try:
                # Use a different approach for stories
                stories_available = False
                try:
                    # First, try to get user's own stories (requires login)
                    stories = L.get_stories(userids=[profile.userid])
                    story_count = 0
                    
                    for story in stories:
                        for item in story.get_items():
                            try:
                                print(f"Downloading story item {story_count + 1}...")
                                L.download_storyitem(item, target=f"{profile_name}_stories")
                                story_count += 1
                                time.sleep(random.uniform(3, 6))
                            except Exception as story_item_error:
                                print(f"Error downloading story item: {story_item_error}")
                                continue
                    
                    if story_count > 0:
                        print(f"Successfully downloaded {story_count} story items!")
                        stories_available = True
                    else:
                        print("No current stories available or not accessible.")
                        
                except instaloader.exceptions.LoginRequiredException:
                    print("Stories require login - authentication may have failed")
                except Exception as stories_error:
                    print(f"Error accessing stories: {stories_error}")
                
            except Exception as stories_outer_error:
                print(f"Outer stories error: {stories_outer_error}")
            
            time.sleep(random.uniform(4, 8))
            
            # 3. Download highlights with corrected method
            print("Checking for highlight reels...")
            try:
                # Use the correct method name for highlights
                highlights_iter = profile.get_highlights()  # This returns an iterator
                highlight_count = 0
                
                for highlight in highlights_iter:
                    try:
                        print(f"Downloading highlight: {highlight.title}")
                        highlight_items = highlight.get_items()
                        
                        for item in highlight_items:
                            try:
                                L.download_storyitem(item, target=f"{profile_name}_highlights/{highlight.title}")
                                highlight_count += 1
                                time.sleep(random.uniform(3, 6))
                            except Exception as highlight_item_error:
                                print(f"Error downloading highlight item: {highlight_item_error}")
                                continue
                                
                    except Exception as highlight_error:
                        print(f"Error downloading highlight '{highlight.title}': {highlight_error}")
                        continue
                
                if highlight_count > 0:
                    print(f"Successfully downloaded {highlight_count} highlight items!")
                else:
                    print("No highlight reels found or accessible.")
                    
            except Exception as highlights_error:
                print(f"Error accessing highlights: {highlights_error}")
            
            time.sleep(random.uniform(4, 8))
            
            # 4. Download posts with better error handling and rate limiting
            print("Downloading 10 latest posts...")
            try:
                posts = profile.get_posts()
                post_count = 0
                successful_downloads = 0
                
                for post in posts:
                    if post_count >= 10:  # Limit to 10 posts
                        break
                        
                    try:
                        print(f"Downloading post {post_count + 1}/10...")
                        
                        # Add more detailed error handling
                        L.download_post(post, target=profile_name)
                        successful_downloads += 1
                        print(f"Post {post_count + 1} downloaded successfully!")
                        
                        # Longer delay between posts to avoid rate limiting
                        time.sleep(random.uniform(8, 15))
                        
                    except instaloader.exceptions.ConnectionException as conn_error:
                        print(f"Connection error for post {post_count + 1}: {conn_error}")
                        print("Waiting longer before next attempt...")
                        time.sleep(random.uniform(20, 30))
                        
                    except Exception as post_error:
                        print(f"Error downloading post {post_count + 1}: {post_error}")
                        
                    finally:
                        post_count += 1
                
                print(f"Successfully downloaded {successful_downloads} out of {post_count} posts!")
                
            except Exception as posts_error:
                print(f"Error downloading posts: {posts_error}")
            
            print(f"Completed all downloads for {profile_name}")
            return True
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"Profile {profile_name} does not exist")
            return False
        except instaloader.exceptions.LoginRequiredException:
            print("Login required - cookies may have expired. Try running the login step again.")
            return False
        except Exception as profile_error:
            print(f"Error accessing profile: {profile_error}")
            return False
        
    except FileNotFoundError:
        print("Cookies file not found. Please run the login function first.")
        return False
    except Exception as e:
        print(f"Error during scraping: {e}")
        return False

def scrape_with_direct_login():
    """Enhanced direct login method with better session management"""
    try:
        L = instaloader.Instaloader(
            sleep=True,
            quiet=False,
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            request_timeout=120,
            max_connection_attempts=5
        )
        
        username = 'tripixel8'
        password = 'Andrewtate@3'
        
        print("Attempting direct login with instaloader...")
        
        # Try to load existing session first
        session_file = f"./{username}_session"
        if os.path.exists(session_file):
            try:
                L.load_session_from_file(username)
                print("Loaded existing session!")
                
                # Test if session is still valid
                test_profile = instaloader.Profile.from_username(L.context, username)
                print("Session is valid!")
                
            except Exception as session_error:
                print(f"Existing session invalid: {session_error}")
                print("Attempting fresh login...")
                L.login(username, password)
                L.save_session_to_file(username)
        else:
            L.login(username, password)
            L.save_session_to_file(username)
            
        print("Login successful!")
        
        # Now scrape content with the authenticated session
        profile_name = "michaelmeusburger"
        profile = instaloader.Profile.from_username(L.context, profile_name)
        
        print(f"Accessing profile: {profile_name}")
        
        # Create directory if it doesn't exist
        os.makedirs(profile_name, exist_ok=True)
        
        # Download profile pic
        try:
            L.download_profile(profile_name, profile_pic_only=True)
            print("Profile picture downloaded!")
        except Exception as pp_error:
            print(f"Profile picture error: {pp_error}")
        
        # Download stories
        try:
            stories = L.get_stories(userids=[profile.userid])
            story_count = 0
            for story in stories:
                for item in story.get_items():
                    L.download_storyitem(item, target=f"{profile_name}_stories")
                    story_count += 1
                    time.sleep(random.uniform(3, 6))
            print(f"Downloaded {story_count} story items!")
        except Exception as e:
            print(f"Stories error: {e}")
        
        # Download highlights
        try:
            highlights = profile.get_highlights()
            highlight_count = 0
            for highlight in highlights:
                for item in highlight.get_items():
                    L.download_storyitem(item, target=f"{profile_name}_highlights/{highlight.title}")
                    highlight_count += 1
                    time.sleep(random.uniform(3, 6))
            print(f"Downloaded {highlight_count} highlight items!")
        except Exception as e:
            print(f"Highlights error: {e}")
        
        # Download 10 latest posts
        posts = profile.get_posts()
        for i, post in enumerate(posts):
            if i >= 10:
                break
            try:
                L.download_post(post, target=profile_name)
                print(f"Downloaded post {i+1}/10")
                time.sleep(random.uniform(8, 12))
            except Exception as post_error:
                print(f"Post {i+1} error: {post_error}")
                continue
            
        print("Direct login method completed!")
        return True
        
    except Exception as e:
        print(f"Direct login error: {e}")
        return False

if __name__ == "__main__":
    print("Starting Instagram scraper...")
    
    # Try the cookie-based method first
    print("Method 1: Using Selenium cookies...")
    login_instagram_with_selenium()
    time.sleep(random.uniform(10, 20))
    
    success = scrape_instagram_content_with_instaloader()
    
    # If cookie method fails, try direct login
    if not success:
        print("\nMethod 1 failed. Trying Method 2: Direct login...")
        success = scrape_with_direct_login()
    
    if success:
        print("Script completed successfully!")
    else:
        print("Script completed with errors. Check output above for details.")