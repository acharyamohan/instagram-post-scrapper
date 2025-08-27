import time
import pickle
import random
import requests
import subprocess
import os
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import instaloader

def login_instagram_with_selenium():
    """Enhanced login with better cookie extraction for stories"""
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--allow-running-insecure-content")

    chromedriver_path = r"D:\Aaltu Faaltu\InstaLoader\chromedriver-win64\chromedriver.exe"
    service = Service(chromedriver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        driver.get("https://www.instagram.com/accounts/login/")
        wait = WebDriverWait(driver, 15)
        
        time.sleep(random.uniform(5, 8))
        
        username_field = wait.until(EC.presence_of_element_located((By.NAME, 'username')))
        time.sleep(random.uniform(2, 4))

        username = 'tripixel8'
        password = 'Andrewtate@3'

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
        
        time.sleep(random.uniform(15, 20))
        
        # Check login success
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[aria-label="Home"]')))
            print("Login successful!")
            
            # Navigate to ensure session is active
            driver.get("https://www.instagram.com/")
            time.sleep(random.uniform(5, 8))
            
            # Visit stories page to activate stories session
            driver.get("https://www.instagram.com/stories/")
            time.sleep(random.uniform(3, 5))
            
        except Exception as e:
            print(f"Login verification failed: {e}")
        
        # Enhanced cookie extraction
        cookies = driver.get_cookies()
        
        # Create session file format that instaloader expects
        session_data = {}
        for cookie in cookies:
            session_data[cookie['name']] = cookie['value']
        
        # Save in multiple formats
        with open("cookies.pkl", "wb") as f:
            pickle.dump(session_data, f)
        
        # Save in instaloader session format
        username_session = 'tripixel8'
        with open(f"{username_session}_session", "wb") as f:
            pickle.dump(session_data, f)
        
        # Also save as JSON for debugging
        with open("session.json", "w") as f:
            json.dump(session_data, f, indent=2)
        
        print("Session data saved in multiple formats.")
        
        # Extract specific tokens that might be needed for stories
        csrf_token = None
        session_id = None
        
        for cookie in cookies:
            if cookie['name'] == 'csrftoken':
                csrf_token = cookie['value']
            elif cookie['name'] == 'sessionid':
                session_id = cookie['value']
        
        if csrf_token and session_id:
            print(f"Extracted CSRF token and session ID for stories authentication")
            
            # Save these specifically for stories
            auth_data = {
                'csrf_token': csrf_token,
                'session_id': session_id,
                'username': username
            }
            
            with open("auth_data.json", "w") as f:
                json.dump(auth_data, f)
        
        time.sleep(random.uniform(5, 10))

    except Exception as e:
        print(f"Error during login: {e}")
    finally:
        driver.quit()

def use_command_line_for_stories(profile_name):
    """Use command line instaloader for stories as module has issues"""
    try:
        print(f"Using command line instaloader for stories from {profile_name}...")
        
        # Command that works according to GitHub issues
        cmd = [
            'python', '-m', 'instaloader',
            '--login=tripixel8',
            profile_name,
            '--stories',
            '--no-captions',
            '--no-compress-json',
            '--no-metadata-json',
            '--no-posts',
            '--dirname-pattern', f'./downloads/{profile_name}'
        ]
        
        print(f"Running command: {' '.join(cmd)}")
        
        # Run the command
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("Stories downloaded successfully via command line!")
            return True
        else:
            print(f"Command line error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("Command timed out")
        return False
    except Exception as e:
        print(f"Command line execution error: {e}")
        return False

def scrape_instagram_content_with_instaloader():
    """Enhanced scraping with better session handling"""
    try:
        # Create instaloader with session file approach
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

        username = 'tripixel8'
        
        # Try to load session file first (this is the preferred method)
        try:
            L.load_session_from_file(username)
            print("Loaded session from file successfully")
            
            # Test authentication
            test_profile = instaloader.Profile.from_username(L.context, username)
            print("Session authentication verified")
            
        except Exception as session_error:
            print(f"Session file loading failed: {session_error}")
            
            # Fallback to cookie method
            try:
                with open("cookies.pkl", "rb") as f:
                    cookie_dict = pickle.load(f)
                
                # Apply cookies to session
                for name, value in cookie_dict.items():
                    L.context._session.cookies.set(name, value, domain='.instagram.com', path='/')
                
                print("Applied cookies to session")
                
                # Test if authenticated
                response = L.context._session.get("https://www.instagram.com/", timeout=30)
                if "login" not in response.url.lower():
                    print("Cookie authentication successful")
                else:
                    print("Cookie authentication failed")
                    return False
                    
            except Exception as cookie_error:
                print(f"Cookie loading also failed: {cookie_error}")
                return False

        profile_name = "prashidikaaa"
        print(f"Accessing profile: {profile_name}")
        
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
        
        # 2. Stories - Use command line method since module has issues
        print("Attempting stories download...")
        stories_success = use_command_line_for_stories(profile_name)
        
        if not stories_success:
            # Try alternative module approach for stories
            print("Command line failed, trying module approach...")
            try:
                # Try getting stories with different approach
                stories_downloaded = 0
                
                # Method 1: Try to get stories directly
                try:
                    stories = L.get_stories(userids=[profile.userid])
                    for story in stories:
                        for item in story.get_items():
                            try:
                                L.download_storyitem(item, target=f"{profile_name}_stories")
                                stories_downloaded += 1
                                time.sleep(random.uniform(3, 6))
                            except Exception as item_error:
                                print(f"Story item error: {item_error}")
                                continue
                                
                except instaloader.exceptions.LoginRequiredException:
                    print("Stories require login - trying alternative method...")
                    
                    # Method 2: Try with own stories first to test authentication
                    try:
                        own_stories = L.get_stories()
                        print("Own stories accessible - authentication working")
                        
                        # Now try target profile stories
                        target_stories = L.get_stories(userids=[profile.userid])
                        for story in target_stories:
                            for item in story.get_items():
                                L.download_storyitem(item, target=f"{profile_name}_stories")
                                stories_downloaded += 1
                                time.sleep(random.uniform(3, 6))
                                
                    except Exception as own_stories_error:
                        print(f"Own stories also failed: {own_stories_error}")
                
                if stories_downloaded > 0:
                    print(f"Downloaded {stories_downloaded} stories via module")
                else:
                    print("No stories downloaded - may require following the account or stories may not be available")
                    
            except Exception as stories_error:
                print(f"Module stories error: {stories_error}")
        
        time.sleep(random.uniform(4, 8))
        
        # 3. Download highlights
        print("Checking for highlight reels...")
        try:
            highlights_iter = profile.get_highlights()
            highlight_count = 0
            
            for highlight in highlights_iter:
                try:
                    print(f"Downloading highlight: {highlight.title}")
                    highlight_items = highlight.get_items()
                    
                    # Create directory for this highlight
                    highlight_dir = f"{profile_name}_highlights/{highlight.title}".replace("/", "_").replace("\\", "_")
                    os.makedirs(highlight_dir, exist_ok=True)
                    
                    for item in highlight_items:
                        try:
                            L.download_storyitem(item, target=highlight_dir)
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
        
        # 4. Download posts with enhanced error handling
        print("Downloading 10 latest posts...")
        try:
            posts = profile.get_posts()
            post_count = 0
            successful_downloads = 0
            
            for post in posts:
                if post_count >= 40:
                    break
                    
                try:
                    print(f"Downloading post {post_count + 1}/40...")
                    L.download_post(post, target=profile_name)
                    successful_downloads += 1
                    print(f"Post {post_count + 1} downloaded successfully!")
                    time.sleep(random.uniform(8, 15))
                    
                except instaloader.exceptions.ConnectionException as conn_error:
                    print(f"Connection error for post {post_count + 1}: {conn_error}")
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
        
    except Exception as e:
        print(f"Error during scraping: {e}")
        return False

def direct_login_method():
    """Direct login method as final fallback"""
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
        
        print("Attempting direct login...")
        
        # Check if session file exists
        if os.path.exists(f"{username}_session"):
            try:
                L.load_session_from_file(username)
                print("Loaded existing session")
                
                # Test session
                test_profile = instaloader.Profile.from_username(L.context, username)
                print("Session valid!")
                
            except Exception:
                print("Session invalid, attempting fresh login...")
                L.login(username, password)
                L.save_session_to_file(username)
        else:
            L.login(username, password)
            L.save_session_to_file(username)
            
        print("Authentication successful!")
        
        # Target profile
        profile_name = "prashidikaaa"
        profile = instaloader.Profile.from_username(L.context, profile_name)
        
        print(f"Accessing profile: {profile_name}")
        
        # Download profile pic
        try:
            L.download_profile(profile_name, profile_pic_only=True)
            print("Profile picture downloaded!")
        except Exception as pp_error:
            print(f"Profile picture error: {pp_error}")
        
        # Try stories with direct login
        try:
            print("Attempting stories download with direct login...")
            stories = L.get_stories(userids=[profile.userid])
            story_count = 0
            
            for story in stories:
                for item in story.get_items():
                    try:
                        L.download_storyitem(item, target=f"{profile_name}_stories")
                        story_count += 1
                        print(f"Downloaded story {story_count}")
                        time.sleep(random.uniform(3, 6))
                    except Exception as story_error:
                        print(f"Story item error: {story_error}")
                        continue
                        
            if story_count > 0:
                print(f"Downloaded {story_count} stories!")
            else:
                print("No stories available or accessible")
                
        except Exception as stories_error:
            print(f"Stories error with direct login: {stories_error}")
        
        # Download posts
        posts = profile.get_posts()
        for i, post in enumerate(posts):
            if i >= 40:
                break
            try:
                L.download_post(post, target=profile_name)
                print(f"Downloaded post {i+1}/40")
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
    print("Starting Enhanced Instagram Scraper...")
    print("Note: Stories download has known issues in instaloader module.")
    print("This script tries multiple methods including command line fallback.")
    
    # Step 1: Enhanced login
    print("\n=== Step 1: Enhanced Login ===")
    login_instagram_with_selenium()
    time.sleep(random.uniform(10, 20))
    
    # Step 2: Try module-based scraping
    print("\n=== Step 2: Module-based Scraping ===")
    success = scrape_instagram_content_with_instaloader()
    
    # Step 3: If module fails, try direct login
    if not success:
        print("\n=== Step 3: Direct Login Fallback ===")
        success = direct_login_method()
    
    if success:
        print("\n=== COMPLETED SUCCESSFULLY ===")
    else:
        print("\n=== COMPLETED WITH ERRORS ===")
        print("Check the output above for specific error details.")
        print("Note: Stories may require following the target account.")