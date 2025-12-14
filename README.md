# Time Series Maps: Hierarchical Visualization of Blood Glucose Time Series Data

![](./paper/figure/overview.png)

We introduce Time Series Maps that offer a scalable approach for rendering visual overviews of arbitrarily large time series data in the form of blood glucose readings.
Existing visual designs for time series often lack scalability or fail to provide overviews to support exploration.
Previous event-based strategies struggle with scalability too, especially with a high volume of events, and are typically limited to categorical data. 
We adopt a hierarchical approach that applies to time series data by focusing on event-based features.
Using two real-world datasets of continuous blood glucose readings, we identify and extract events of significance and structure them into visual hierarchies.
Time Series Maps provide time-oriented overviews and seamlessly link important blood glucose events to their respective time-oriented views.
Our approach yields a novel overview of time series data in the form of blood glucose readings, offering health data analysts a new way to explore time series data.
We evaluate the approach through the application to two long time series datasets.
We report health data expert guidance and feedback on our application as part of the evaluation.

# Instructions

Navigate to the frontend directory:
```bash
cd code/frontend
```

Install dependencies:
```bash
npm install
```

Run the frontend:
```bash
npm dev
```