from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


def take_screenshot(driver, ss_counter):
    screenshot_path = f"{ss_counter}.png"
    driver.save_screenshot(screenshot_path)
    print(f"Screenshot saved to {screenshot_path}")


def test_case(browser_name):
    ss_counter = 1
    try:
        if browser_name == 'chrome':
            driver = webdriver.Chrome()
        elif browser_name == 'firefox':
            driver = webdriver.Firefox()
        else:
            raise ValueError(f"Unsupported browser: {browser_name}")

        driver.maximize_window()
        wait = WebDriverWait(driver, 20)

        driver.get('https://useinsider.com/')

        try:
            responsive_banner = wait.until(EC.presence_of_all_elements_located((By.ID, "ins-responsive-banner")))
            close = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".ins-close-button")))
            close.click()
            print("Responsive banner is closed.")
        except TimeoutException:
            print("Responsive banner is not visible.")

        try:
            accept_all_button = wait.until(EC.element_to_be_clickable((By.ID, "wt-cli-accept-all-btn")))
            accept_all_button.click()
            print("Cookies accepted.")
        except TimeoutException:
            print("Cookie button cannot be found or already accepted.")

        #Step 1 = Visit "Insider" and check it is open.

        assert "Insider" in driver.title, "Driver title is not included 'Insider'"
        print("Home page is opened.")

        #Step 2 = Company -> Careers. Check "Locations", "Teams", "Life at Insider"    

        wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Company"))).click()
        print("Clicked 'Company' link.")
        wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Careers"))).click()
        print("Clicked 'Careers' link.")

        locations = wait.until(EC.visibility_of_element_located((By.ID, "career-our-location")))
        assert locations.is_displayed(), "'Locations is not visible.'"
        print("Locations here.")

        teams = driver.find_element(By.ID, "career-find-our-calling")
        assert teams.is_displayed(), "'Teams' is not visible."
        print("Teams here.")

        life_at_insider = driver.find_element(By.XPATH, "//*[text()='Life at Insider']")
        assert life_at_insider.is_displayed(), "'Life at Insider' is not visible."
        print("Life at Insider here.")

        #Step 3 = Filter QA jobs.

        driver.get("https://useinsider.com/careers/quality-assurance/")

        all_jobs = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, 'See all QA jobs')))
        all_jobs.click()
        print("Clicked 'All jobs' button.")

        #wait until filter is visible
        wait.until(EC.visibility_of_element_located((By.XPATH, '//span[@title="Quality Assurance"]')))

        dropdown_element = wait.until(EC.element_to_be_clickable((By.ID,"select2-filter-by-location-container")))
        dropdown_element.click()
        print("Location search dropdown opened.")

        if dropdown_element.is_displayed() and dropdown_element.is_enabled():
            click_on_option = wait.until(EC.element_to_be_clickable((By.XPATH,"//li[contains(@id, 'Istanbul, Turkiye')]")))
            driver.execute_script("arguments[0].focus();", click_on_option)
            click_on_option.click()
            print("Choose 'Istanbul, Turkiye'.")
            selected_text_element = text_selected = wait.until(EC.presence_of_element_located((By.ID,"select2-filter-by-location-container")))
            assert selected_text_element.is_displayed(), "Location is not selected correctly."
            text_selected = selected_text_element.text
            print("Selected location is: " + text_selected)
            
        position_list = wait.until(EC.presence_of_element_located((By.ID,'jobs-list')))
        assert position_list.is_displayed(), "There is no job matching with your filter."
        print("There are jobs matching with your filter.")

        try:
            wait.until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, ".position-list-item-wrapper .position-title"), "Quality Assurance"))
            print("Quality assurance jobs are loaded.")
        except TimeoutException:
            print("There is no job post for 'Quality Assurance'.")

        job_posts = driver.find_elements(By.CSS_SELECTOR, ".position-list-item-wrapper")
        assert len(job_posts) > 0, "There is no job matching with your filter."
        print("Quality assurance job posts number: " , len(job_posts))

        for job in job_posts:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", job)
            driver.execute_script("arguments[0].focus();", job)
            position = job.find_element(By.CSS_SELECTOR, ".position-title").text
            department = job.find_element(By.CSS_SELECTOR, ".position-department").text
            location = job.find_element(By.CSS_SELECTOR, ".position-location").text
            
            print(f"Current job post: Position='{position}', Department='{department}', Location='{location}'")
            
            assert "Quality Assurance" in position
            assert "Quality Assurance" in department
            assert "Istanbul, Turkiye" in location
                        
            original_window = driver.current_window_handle
        
            view_role_button = job.find_element(By.CSS_SELECTOR, "a")
            view_role_button.click()
        
            wait.until(EC.number_of_windows_to_be(2))
            for window in driver.window_handles:
                if window != original_window:
                    driver.switch_to.window(window)
                    break
        
            wait.until(EC.url_contains("lever.co"))
            assert "lever.co" in driver.current_url, "Redirected link is not correct."
            print(f"Redirected to job post page. URL: {driver.current_url}")

            driver.close()
            driver.switch_to.window(original_window)

    except Exception as e:
        take_screenshot(driver, ss_counter)
        ss_counter += 1
        print(f"Exception occurred: {str(e)}")

    finally:
        driver.quit()


if __name__ == '__main__':
    for browser_name in ['chrome','firefox']:
        test_case(browser_name)