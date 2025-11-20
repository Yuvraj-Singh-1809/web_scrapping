from selenium import webdriver
from bs4 import BeautifulSoup
import pandas as pd
import time
import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

# Set up Selenium WebDriver
driver = webdriver.Chrome()
driver.get("https://www.imdb.com/chart/top/")

time.sleep(10)  # Adjust sleep time if necessary

soup = BeautifulSoup(driver.page_source, 'html.parser')

# Close the driver after loading the page source
driver.quit()

movies = []
i = 1



for row in soup.select('.ipc-metadata-list-summary-item'):  
    try:
        title = row.find('h3', class_='ipc-title__text').text
        year = row.find('span', class_='sc-e8bccfea-7 hvVhYi cli-title-metadata-item')
        year = year.text.strip("()") if year else "N/A"
        rating = row.find('span', class_='ipc-rating-star--rating')
        rating = rating.text if rating else "N/A"

        metadata_div = row.find('div', class_='sc-300a8231-6')
        movie_len = metadata_div.find_all('span')[1].text.strip() if metadata_div else "N/A"

        vote_count_span = row.find('span', class_='ipc-rating-star--voteCount')
        vote_count = vote_count_span.text if vote_count_span else "N/A"

        link = "https://www.imdb.com" + row.find('a')['href']

        # Fetch movie details page
        time.sleep(2)  # Prevents getting blocked
        movie_response = requests.get(link, headers=headers)

        if movie_response.status_code == 200:
            movie_soup = BeautifulSoup(movie_response.text, 'html.parser')
            genres = [g.text for g in movie_soup.find_all('span', class_="ipc-chip__text")]
            all_genre = ', '.join(genres) if genres else "N/A"
        else:
            all_genre = "N/A"

        movies.append({
            'Title': title,
            'Year': year,
            'Rating': rating,
            'Length': movie_len,
            'Vote Count': vote_count,
            'Genre': all_genre
        })
    except Exception as e:
        print(f"Error scraping movie {i}: {e}")

    i += 1

# Convert to DataFrame
df_movies = pd.DataFrame(movies)

# Save to CSV
df_movies.to_csv('imdb_top_100.csv', index=False)

print("Scraping IMDb Top 100 Movies completed!")
