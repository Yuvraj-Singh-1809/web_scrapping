import requests
from bs4 import BeautifulSoup
import pandas as pd

# URL of IMDb's Top 100 Movies
IMDB_URL = "https://www.imdb.com/chart/top/"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}
response = requests.get(IMDB_URL, headers=headers)
#print(response.text)
# Fetch the webpage
print("status-code:",response.status_code)
soup = BeautifulSoup(response.text, 'html.parser')
#print(soup.prettify())

all_li = soup.find_all('li',class_="ipc-metadata-list-summary-item sc-4929eaf6-0 DLYcv cli-parent")
size = len(all_li)
print("Number of movies:", size)
for i in all_li:
    print(i.attrs)

# Extract movies
#<span class="sc-300a8231-7 eaXxft cli-title-metadata-item">1994</span>
#<span class="ipc-rating-star--rating">9.3</span>
movies = []
for row in soup.select('.ipc-metadata-list-summary-item.sc-4929eaf6-0.DLYcv.cli-parent'):  # Get top 100 rows
    title = row.find('h3', class_='ipc-title__text').text
    year = row.find('span', class_='sc-300a8231-7 eaXxft cli-title-metadata-item').text.strip("()")
    rating = row.find('span', class_='ipc-rating-star--rating').text
    link = "https://www.imdb.com" + row.find('a')['href']  # Link to movie page
    
    # Fetch individual movie page for genre and cast
    movie_response = requests.get(link)
    movie_soup = BeautifulSoup(movie_response.text, 'html.parser')
    
    # Extract genre
    #genre = [g.text for g in movie_soup.select('div[class*="GenresAndPlot"] a')]
    
    # Extract cast
    #cast = [c.text.strip() for c in movie_soup.select('table.cast_list tr td:nth-of-type(2) a')[:5]]
    
    # Append the data
    movies.append({
        'Title': title,
        'Year': year,
        'Rating': rating
        #'Genre': ", ".join(genre),
        #'Cast': ", ".join(cast)
    })

# Convert to DataFrame
df_movies = pd.DataFrame(movies)

# Save to CSV
df_movies.to_csv('IMDb_Top_100_Movies.csv', index=False)

print("Scraping IMDb Top 100 Movies completed!")
