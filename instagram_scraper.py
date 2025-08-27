import time
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import instaloader

# Selenium login setup
def login_instagram_with_selenium():
    # Chrome options (use headless mode for automation)
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Optional: for headless mode (background browser)
    chrome_options.add_argument("--disable-gpu")  # Optional: for GPU disable
    chrome_options.add_argument("--no-sandbox")  # Additional stability option
    chrome_options.add_argument("--disable-dev-shm-usage")  # Additional stability option

    # Option 1: Use your existing ChromeDriver (now compatible with Chrome 138)
    chromedriver_path = r"D:\Aaltu Faaltu\InstaLoader\chromedriver-win64\chromedriver.exe"
    service = Service(chromedriver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Option 2: Or use WebDriver Manager (uncomment the lines below and comment the lines above)
    # service = Service(ChromeDriverManager().install())
    # driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Open Instagram login page
        driver.get("https://www.instagram.com/accounts/login/")
        
        # Wait for page to load
        time.sleep(3)

        # Enter credentials (replace with your credentials)
        username = 'tripixel'
        password = 'Andrewtate@3'

        # Locate and fill in username and password fields
        username_field = driver.find_element(By.NAME, 'username')
        password_field = driver.find_element(By.NAME, 'password')

        username_field.send_keys(username)
        password_field.send_keys(password)
        
        # Press Enter to submit the login form
        password_field.send_keys(Keys.RETURN)
        
        # Wait for login to complete (adjust the time as necessary)
        time.sleep(5)
        
        # Save cookies after login
        with open("cookies.pkl", "wb") as f:
            pickle.dump(driver.get_cookies(), f)
        print("Login successful, cookies saved.")

    except Exception as e:
        print(f"Error during login: {e}")
    finally:
        # Close the browser
        driver.quit()

# Instaloader session setup (Load cookies and scrape content)
def scrape_instagram_content_with_instaloader():
    try:
        # Load saved cookies using Instaloader
        L = instaloader.Instaloader()

        # Load cookies from file
        with open("cookies.pkl", "rb") as f:
            cookies = pickle.load(f)

        # Use the cookies to log in without re-entering credentials
        for cookie in cookies:
            L.context._session.cookies.set(cookie['name'], cookie['value'])

        # Now you can scrape content using Instaloader
        # Example: Download posts from a public profile
        profile_name = "natgeo"  # Replace with the username of the profile you want to scrape
        
        # Get the profile object
        profile = instaloader.Profile.from_username(L.context, profile_name)
        
        # Download profile picture and posts separately
        L.download_profile(profile_name, profile_pic_only=True)  # Download profile picture
        
        # Download posts (specify how many posts you want)
        post_count = 0
        max_posts = 10  # Limit to first 10 posts
        
        print(f"Starting to download posts from {profile_name}...")
        for post in profile.get_posts():
            if post_count >= max_posts:
                break
            L.download_post(post, target=profile_name)
            post_count += 1
            print(f"Downloaded post {post_count}/{max_posts}")
        
        print(f"Successfully downloaded {post_count} posts from {profile_name}")
        
    except FileNotFoundError:
        print("Cookies file not found. Please run the login function first.")
    except Exception as e:
        print(f"Error during scraping: {e}")

# Main program
if __name__ == "__main__":
    # Step 1: Log in using Selenium and save cookies
    login_instagram_with_selenium()

    # Step 2: Scrape Instagram content using Instaloader (load session from cookies)
    scrape_instagram_content_with_instaloader()