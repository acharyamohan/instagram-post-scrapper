import time
import pickle
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import instaloader

# Selenium login setup with better session handling
def login_instagram_with_selenium():
    # Chrome options with anti-detection measures
    chrome_options = Options()
    # Remove headless mode to avoid detection
    # chrome_options.add_argument("--headless")  # Comment this out for better success
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")

    # Use your existing ChromeDriver
    chromedriver_path = r"D:\Aaltu Faaltu\InstaLoader\chromedriver-win64\chromedriver.exe"
    service = Service(chromedriver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Execute script to hide automation
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        # Open Instagram login page
        driver.get("https://www.instagram.com/accounts/login/")
        
        # Wait for page to load properly
        wait = WebDriverWait(driver, 10)
        
        # Wait for username field to be present
        username_field = wait.until(EC.presence_of_element_located((By.NAME, 'username')))
        
        # Human-like delays
        time.sleep(random.uniform(2, 4))

        # Enter credentials
        username = 'tripixel8'
        password = 'Andrewtate@3'

        # Type username with human-like delays
        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        time.sleep(random.uniform(1, 2))
        
        # Find and fill password field
        password_field = driver.find_element(By.NAME, 'password')
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
        
        time.sleep(random.uniform(1, 2))
        
        # Submit the form
        password_field.send_keys(Keys.RETURN)
        
        # Wait longer for login to complete
        time.sleep(random.uniform(8, 12))
        
        # Check if login was successful by looking for a known element
        try:
            # Look for the Instagram home page elements
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[aria-label="Home"]')))
            print("Login successful!")
        except:
            print("Login may have failed or requires additional verification")
        
        # Save cookies after successful login
        with open("cookies.pkl", "wb") as f:
            pickle.dump(driver.get_cookies(), f)
        print("Cookies saved.")
        
        # Stay logged in for a bit to establish session
        time.sleep(random.uniform(5, 10))

    except Exception as e:
        print(f"Error during login: {e}")
    finally:
        driver.quit()

# Improved Instaloader session with better cookie handling
def scrape_instagram_content_with_instaloader():
    try:
        # Create Instaloader instance with custom settings for rate limiting
        L = instaloader.Instaloader(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            request_timeout=60,
            max_connection_attempts=1,
            sleep=True,  # Enable sleep between requests
            quiet=False  # Show what's happening
        )

        # Load cookies from file
        with open("cookies.pkl", "rb") as f:
            cookies = pickle.load(f)

        # Properly set cookies in the session
        for cookie in cookies:
            if 'domain' in cookie and cookie['domain'].endswith('.instagram.com'):
                L.context._session.cookies.set(
                    cookie['name'], 
                    cookie['value'], 
                    domain=cookie.get('domain', '.instagram.com'),
                    path=cookie.get('path', '/')
                )

        # Test the session by trying to access Instagram
        try:
            # Try to get a simple profile first to test authentication
            profile_name = "michaelmeusburger"
            print(f"Attempting to access profile: {profile_name}")
            
            # Add delays to mimic human behavior
            time.sleep(random.uniform(2, 5))
            
            profile = instaloader.Profile.from_username(L.context, profile_name)
            print(f"Successfully accessed profile: {profile.username}")
            print(f"Profile has {profile.mediacount} posts")
            
            # Download profile picture
            print("Downloading profile picture...")
            L.download_profile(profile_name, profile_pic_only=True)
            print("Profile picture downloaded successfully!")
            
            # Add delay before trying stories
            time.sleep(random.uniform(5, 10))
            
            # Download stories if available
            print(f"Checking for stories from {profile_name}...")
            try:
                # Check if profile has stories
                if profile.has_highlight_reels or profile.has_viewable_story:
                    print("Stories found! Downloading...")
                    
                    # Download current stories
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
                            print("No story items were downloaded.")
                    
                    except Exception as stories_error:
                        print(f"Error accessing stories: {stories_error}")
                    
                    # Try to download highlight reels
                    time.sleep(random.uniform(3, 7))
                    try:
                        print("Checking for highlight reels...")
                        highlights = profile.get_highlight_reels()
                        highlight_count = 0
                        
                        for highlight in highlights:
                            try:
                                print(f"Downloading highlight: {highlight.title}")
                                L.download_highlight(highlight, target=profile_name)
                                highlight_count += 1
                                time.sleep(random.uniform(5, 10))
                            except Exception as highlight_error:
                                print(f"Error downloading highlight '{highlight.title}': {highlight_error}")
                                continue
                        
                        if highlight_count > 0:
                            print(f"Successfully downloaded {highlight_count} highlight reels!")
                        else:
                            print("No highlight reels found or accessible.")
                            
                    except Exception as highlights_error:
                        print(f"Error accessing highlights: {highlights_error}")
                
                else:
                    print("No stories or highlights available for this profile.")
                    
            except Exception as story_check_error:
                print(f"Error checking for stories: {story_check_error}")
            
            print(f"Completed downloads for {profile_name}")
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"Profile {profile_name} does not exist")
        except instaloader.exceptions.LoginRequiredException:
            print("Login required - cookies may have expired or be invalid")
        except Exception as profile_error:
            print(f"Error accessing profile: {profile_error}")
        
    except FileNotFoundError:
        print("Cookies file not found. Please run the login function first.")
    except Exception as e:
        print(f"Error during scraping: {e}")

# Main program
if __name__ == "__main__":
    print("Starting Instagram scraper...")
    
    # Step 1: Log in using Selenium and save cookies
    print("Step 1: Logging in with Selenium...")
    login_instagram_with_selenium()
    
    # Wait between login and scraping
    print("Waiting before starting scraping...")
    time.sleep(random.uniform(10, 20))
    
    # Step 2: Scrape Instagram content using Instaloader
    print("Step 2: Starting scraping with Instaloader...")
    scrape_instagram_content_with_instaloader()
    
    print("Script completed.")