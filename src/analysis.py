import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Load the dataset
df = pd.read_csv("IMDb_Top_Rated_Movies.csv")

# Data Cleaning

# 1. Clean Length column
def convert_length(length_str):
    if pd.isna(length_str) or length_str == "N/A":
        return np.nan
    try:
        # Handle cases like "2h 22m", "1h", "45m"
        if 'h' in length_str and 'm' in length_str:
            parts = length_str.split('h')
            hours = parts[0].strip()
            mins = parts[1].replace('m', '').strip()
            return int(hours) * 60 + int(mins)
        elif 'h' in length_str:
            return int(length_str.replace('h', '').strip()) * 60
        elif 'm' in length_str:
            return int(length_str.replace('m', '').strip())
        else:
            return np.nan
    except:
        return np.nan

df['Length_min'] = df['Length'].apply(convert_length)

# 2. Clean Vote Count column
def convert_votes(vote_str):
    if pd.isna(vote_str) or vote_str == "N/A":
        return np.nan
    try:
        # Remove parentheses and non-breaking spaces
        clean_str = vote_str.replace('(', '').replace(')', '').replace('\xa0', '')
        
        # Handle M (millions) and K (thousands)
        if 'M' in clean_str:
            return float(clean_str.replace('M', '')) * 1_000_000
        elif 'K' in clean_str:
            return float(clean_str.replace('K', '')) * 1_000
        else:
            return float(clean_str)
    except:
        return np.nan

df['Vote_Count'] = df['Vote Count'].apply(convert_votes)

# 3. Clean Genre column
df['Genre'] = df['Genre'].str.replace(", Back to top", "")

# =============================================
# Data Analysis and Visualization
# =============================================

# 1. Distribution of Ratings
plt.figure(figsize=(10, 6))
sns.histplot(df['Rating'], bins=20, kde=True, color='skyblue')
plt.title('Distribution of IMDb Ratings')
plt.xlabel('Rating')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()

# 2. Distribution of Release Years
plt.figure(figsize=(12, 6))
sns.histplot(df['Year'], bins=30, color='salmon')
plt.title('Distribution of Movie Release Years')
plt.xlabel('Year')
plt.ylabel('Number of Movies')
plt.xticks(rotation=45)
plt.grid(True)
plt.show()

# 3. Movie Length Analysis
plt.figure(figsize=(10, 6))
sns.histplot(df['Length_min'], bins=20, kde=True, color='lightgreen')
plt.title('Distribution of Movie Lengths (in Minutes)')
plt.xlabel('Length (minutes)')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()

# 4. Boxplot of Length by Decade
df['Decade'] = (df['Year'] // 10) * 10
plt.figure(figsize=(12, 6))
sns.boxplot(x='Decade', y='Length_min', data=df, palette='viridis')
plt.title('Movie Lengths by Decade')
plt.xlabel('Decade')
plt.ylabel('Length (minutes)')
plt.xticks(rotation=45)
plt.grid(True)
plt.show()

# 5. Rating vs. Vote Count
plt.figure(figsize=(10, 6))
sns.scatterplot(x='Rating', y='Vote_Count', data=df, alpha=0.6, color='purple')
plt.title('Rating vs. Vote Count')
plt.xlabel('Rating')
plt.ylabel('Vote Count')
plt.grid(True)
plt.show()

# 6. Top 10 Most Voted Movies
top_voted = df.nlargest(10, 'Vote_Count')
plt.figure(figsize=(12, 6))
sns.barplot(x='Vote_Count', y='Title', data=top_voted, palette='magma')
plt.title('Top 10 Most Voted Movies')
plt.xlabel('Vote Count')
plt.ylabel('Movie Title')
plt.grid(True)
plt.show()

# 7. Genre Analysis
all_genres = df['Genre'].str.split(', ').explode()
genre_counts = all_genres.value_counts().head(15)

plt.figure(figsize=(12, 6))
genre_counts.plot(kind='barh', color='teal')
plt.title('Top 15 Most Common Genres')
plt.xlabel('Frequency')
plt.ylabel('Genre')
plt.grid(True)
plt.show()

# 8. Correlation Analysis
corr = df[['Rating', 'Year', 'Length_min', 'Vote_Count']].corr()
plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, cmap='coolwarm', center=0)
plt.title('Correlation Heatmap')
plt.show()

# 9. Top 10 Highest-Rated Movies
top_rated = df.nlargest(10, 'Rating')
plt.figure(figsize=(12, 6))
sns.barplot(x='Rating', y='Title', data=top_rated, palette='plasma')
plt.title('Top 10 Highest-Rated Movies')
plt.xlabel('Rating')
plt.ylabel('Movie Title')
plt.grid(True)
plt.show()

# 10. Trends Over Time
plt.figure(figsize=(12, 6))
sns.lineplot(x='Decade', y='Rating', data=df, marker='o', ci=None, color='orange')
plt.title('Average IMDb Rating by Decade')
plt.xlabel('Decade')
plt.ylabel('Average Rating')
plt.grid(True)
plt.show()

# 11. Animated vs. Live-Action Comparison
df['Is_Animated'] = df['Genre'].str.contains('Animation')
animated_stats = df.groupby('Is_Animated')['Rating'].mean()
plt.figure(figsize=(8, 5))
animated_stats.plot(kind='bar', color=['blue', 'green'])
plt.title('Average Rating: Animated vs. Live-Action')
plt.xlabel('Is Animated?')
plt.ylabel('Average Rating')
plt.xticks([0, 1], ['Live-Action', 'Animated'], rotation=0)
plt.grid(True)
plt.show()

# ... [previous code remains the same until the last visualization] ...

# 12. Genre Evolution per Decade
# Get top 5 genres
top_genres = all_genres.value_counts().head(5).index.tolist()

# Create a dataframe with decade and genre counts
genre_decade = df.assign(Genre=df['Genre'].str.split(', ')).explode('Genre')
genre_decade = genre_decade[genre_decade['Genre'].isin(top_genres)]
genre_decade_counts = genre_decade.groupby(['Decade', 'Genre']).size().unstack().fillna(0)

plt.figure(figsize=(14, 7))
genre_decade_counts.plot(kind='bar', stacked=True, colormap='viridis')
plt.title('Genre Popularity by Decade (Top 5 Genres)')
plt.xlabel('Decade')
plt.ylabel('Number of Movies')
plt.xticks(rotation=45)
plt.legend(title='Genre', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)
plt.tight_layout()
plt.show()

# 13. Rating vs Movie Length with Regression
plt.figure(figsize=(12, 6))
sns.regplot(x='Length_min', y='Rating', data=df, 
            scatter_kws={'alpha':0.5, 'color':'purple'},
            line_kws={'color':'red'})
plt.title('Rating vs Movie Length (with Regression Line)')
plt.xlabel('Movie Length (minutes)')
plt.ylabel('IMDb Rating')
plt.grid(True)
plt.show()

# 14. Rating vs Movie Length (Hexbin plot for density)
plt.figure(figsize=(12, 6))
sns.jointplot(x='Length_min', y='Rating', data=df, 
              kind='hex', color='green',
              height=8, ratio=4)
plt.suptitle('Density Plot: Rating vs Movie Length', y=1.02)
plt.tight_layout()
plt.show()

# ... [previous code remains the same until the last visualization] ...

# 15. Movie Length vs Movie Name (Top 20 Longest and Shortest)
plt.figure(figsize=(14, 12))

# Create subplots for longest and shortest movies
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 16))

# Top 20 Longest Movies
longest = df.nlargest(20, 'Length_min')
sns.barplot(x='Length_min', y='Title', data=longest, palette='Reds_r', ax=ax1)
ax1.set_title('Top 20 Longest Movies', fontsize=14)
ax1.set_xlabel('Length (minutes)', fontsize=12)
ax1.set_ylabel('Movie Title', fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.7)

# Top 20 Shortest Movies
shortest = df.nsmallest(20, 'Length_min')
sns.barplot(x='Length_min', y='Title', data=shortest, palette='Blues_r', ax=ax2)
ax2.set_title('Top 20 Shortest Movies', fontsize=14)
ax2.set_xlabel('Length (minutes)', fontsize=12)
ax2.set_ylabel('Movie Title', fontsize=12)
ax2.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
plt.show()

# 16. All Movies Length Comparison (Interactive Version - uncomment if using Jupyter)
# from bokeh.plotting import figure, show, output_notebook
# from bokeh.models import ColumnDataSource, HoverTool
# output_notebook()
# source = ColumnDataSource(df)
# p = figure(y_range=df['Title'], height=800, width=800, 
#           title="Movie Length Comparison",
#           tools="pan,wheel_zoom,box_zoom,reset,hover")
# p.hbar(y='Title', right='Length_min', height=0.8, source=source)
# p.add_tools(HoverTool(tooltips=[("Title", "@Title"), ("Length", "@Length_min mins")]))
# show(p)

# ... [previous code remains the same until the last visualization] ...

# 16. Genre vs Rating Analysis

# First, let's clean and prepare the genre data
df['Genre'] = df['Genre'].str.replace(", Back to top", "")
all_genres = df['Genre'].str.split(', ').explode()

# Get top 15 most common genres for analysis
top_genres = all_genres.value_counts().head(15).index.tolist()

# Create a dataframe with exploded genres
genre_ratings = df.assign(Genre=df['Genre'].str.split(', ')).explode('Genre')
genre_ratings = genre_ratings[genre_ratings['Genre'].isin(top_genres)]

# Plot 1: Average Rating by Genre (Top 15 Genres)
plt.figure(figsize=(14, 7))
sns.barplot(x='Genre', y='Rating', data=genre_ratings, 
            estimator=np.mean, ci=None, palette='viridis',
            order=genre_ratings.groupby('Genre')['Rating'].mean().sort_values(ascending=False).index)
plt.title('Average IMDb Rating by Genre (Top 15 Genres)', fontsize=14)
plt.xlabel('Genre', fontsize=12)
plt.ylabel('Average Rating', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.axhline(df['Rating'].mean(), color='red', linestyle='--', 
            label=f'Overall Average: {df["Rating"].mean():.2f}')
plt.legend()
plt.grid(True, axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

# Plot 2: Rating Distribution by Genre (Boxplot)
plt.figure(figsize=(14, 7))
sns.boxplot(x='Genre', y='Rating', data=genre_ratings,
            order=genre_ratings.groupby('Genre')['Rating'].median().sort_values(ascending=False).index,
            palette='coolwarm')
plt.title('Rating Distribution by Genre (Top 15 Genres)', fontsize=14)
plt.xlabel('Genre', fontsize=12)
plt.ylabel('IMDb Rating', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.axhline(df['Rating'].mean(), color='red', linestyle='--', 
            label=f'Overall Average: {df["Rating"].mean():.2f}')
plt.legend()
plt.grid(True, axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

# Plot 3: Violin Plot showing Rating Density by Genre
plt.figure(figsize=(14, 7))
sns.violinplot(x='Genre', y='Rating', data=genre_ratings,
               order=genre_ratings.groupby('Genre')['Rating'].median().sort_values(ascending=False).index,
               palette='Spectral', inner='quartile')
plt.title('Rating Density Distribution by Genre', fontsize=14)
plt.xlabel('Genre', fontsize=12)
plt.ylabel('IMDb Rating', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.axhline(df['Rating'].mean(), color='black', linestyle='--', 
            label=f'Overall Average: {df["Rating"].mean():.2f}')
plt.legend()
plt.grid(True, axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

# ... [previous code remains the same until the last visualization] ...

# 17. Classic vs. Modern Movies Comparison

# Define classics (pre-1980) and modern (post-2000) films
df['Era'] = pd.cut(df['Year'],
                   bins=[0, 1979, 1999, 2024],
                   labels=['Classic (Pre-1980)', 'Transition (1980-1999)', 'Modern (2000-Present)'])

plt.figure(figsize=(14, 8))

# Plot 1: Rating Distribution by Era
plt.subplot(2, 2, 1)
sns.boxplot(x='Era', y='Rating', data=df, palette='pastel')
plt.title('Rating Distribution by Era')
plt.xlabel('')
plt.ylabel('IMDb Rating')
plt.xticks(rotation=15)
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

# Plot 2: Runtime Comparison
plt.subplot(2, 2, 2)
sns.barplot(x='Era', y='Length_min', data=df, estimator=np.median, palette='coolwarm')
plt.title('Median Runtime by Era')
plt.xlabel('')
plt.ylabel('Runtime (minutes)')
plt.xticks(rotation=15)
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

# Plot 3: Genre Prevalence Shift
top_genres = ['Drama', 'Crime', 'Action', 'Adventure', 'Comedy']
genre_era = df.assign(Genre=df['Genre'].str.split(', ')).explode('Genre')
genre_era = genre_era[genre_era['Genre'].isin(top_genres)]
genre_counts = genre_era.groupby(['Era', 'Genre']).size().unstack()

plt.subplot(2, 2, 3)
genre_counts.plot(kind='bar', stacked=True, ax=plt.gca(), colormap='viridis')
plt.title('Genre Popularity Shift Across Eras')
plt.xlabel('Era')
plt.ylabel('Number of Movies')
plt.xticks(rotation=15)
plt.legend(title='Genre', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

# Plot 4: Vote Count Comparison
plt.subplot(2, 2, 4)
sns.barplot(x='Era', y='Vote_Count', data=df, estimator=np.median, palette='mako')
plt.title('Median Vote Count by Era')
plt.xlabel('')
plt.ylabel('Vote Count (millions)')
plt.xticks(rotation=15)
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.suptitle('Classic vs. Modern Movies: Key Comparisons', y=1.02, fontsize=16)
plt.show()