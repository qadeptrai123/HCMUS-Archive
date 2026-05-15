### Objective 13
- Rationale choosing objective: Segment publishers to identify market leaders, mid-tier competitors, and quality-focused niche publishers.

#### Metrics
- Normalized publisher performance features (sales, number of books, average rating).

#### Charts
- **3D cluster scatter plot:** Chosen to visually map publishers across 3 key performance metrics (sales, quantity, rating), explicitly isolating the boundaries of Market leaders (Cluster 3) from the mass of Niche publishers.
- **Cluster distribution chart:** Chosen to quantify the exact publisher counts within each segment, highlighting the extreme disparity between the large base of niche publishers (Cluster 0) and the few elite competitors.
- *[Code cell reserved]*
- ![3D K-Means Clusters](../output/objective_13_3d_clusters.png)
- ![Cluster Distribution](../output/objective_13_cluster_dist.png)

#### Conclusion
- **Cluster 3 (Market leaders):** Only 2 entities (NXB Trẻ, Nhã Nam) are all-metrics-high outliers. Surprisingly, they account for over 25% of all recorded sales, highlighting a massive "Winner-take-all" dynamic.
- **Cluster 4 (Competitors):** 9 entities with low books, mid sales, and high rating. They are strong competitors with consistent reader trust.
- **Cluster 0 (Niche publishers):** 505 entities (mostly "look books") that focus on quality instead of quantity. Many of these niche publishers maintain a higher average rating than the market leaders, proving that smaller scale often allows for tighter quality control or more dedicated fanbases.


### Objective: Factors affecting price of books titles
- Rationale choosing objective: Determine how physical specifications, publisher segments, and engagement metrics drive the book's market price using machine learning interpretations.

#### Metrics
- Target: `original_price`
- Features: `book_cover`, `number_of_page`, `publisher_vn`, `review_count`, `day_ago_created`.
- Model evaluation: Extremely randomized trees ($R^2$ score ~30%) using a pipeline of correlation filtering $\rightarrow$ one-hot encoding $\rightarrow$ feature selection $\rightarrow$ SHAP interpretation (dropped quantity).

#### Charts
- **SHAP feature importance & beeswarm plots:** Chosen to visualize the directional impact and dominance of specific physical or brand attributes on the predicted price.
- *[Code cell reserved]*
- *[Output: SHAP importance and beeswarm charts]*

#### Conclusion
- **Feature dominance (`book_cover_Bìa cứng` & `number_of_page`):** Book's cover type and length are most important. Physical attributes completely dominate feature importance; high values strongly push the predicted output higher. This suggests that production values dictate the book's market price.
- **Publisher segmentation:** Publisher is important. Between educational/business publishers (`Nhân Trí Việt`, `Alphabooks`) and mass-market children's publishers (`NXB Kim Đồng`), first have more market cap, showing 2 different segments with opposing pricing impacts.
- **Engagement vs. specs:** `review_count` and `day_ago_created` have much smaller or mixed impacts compared to the structural features or the publisher brand.