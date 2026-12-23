# Plotting

## Hover Details

Open the chart toolbar and select **Hover Details** (the speech bubble icon).
Unlike the coordinate locator, this tool snaps to plotted data. It searches
the axes under the mouse, using display-pixel distance, and hides the tooltip
when no target is close. Lines and scatter plots snap to samples, not
interpolated values. Bars snap to individual segments, including stacked and
horizontal bars. A stacked segment reports its own value, not the cumulative
total at its edge.

The tooltip uses the axis labels as keys, falling back to `x` and `y` for
unlabeled axes. Set `hover_show_x` or `hover_show_y` to `False` to omit that
axis. You can enable the tool programmatically with `show_hover`, including
on a standalone `MorphPlotWidget`.

To add your own fields, assign a `hover_data` callback that takes the selected
artist and a zero-based index and returns a mapping (or `None`). For a line
or scatter plot, this is the sample index. For a bar, the selected artist is
the segment's rectangle and the index is its position in that bar container.

```python
line, = ax.plot([1, 2, 3], [4, 5, 6])
sample_ids = ['A-01', 'A-02', 'A-03']
chart.figure = fig
plot = chart.plot_widget
plot.hover_show_y = False
plot.hover_data = lambda artist, index: (
    {'Sample': sample_ids[index]} if artist is line else None
)
```

For a boxplot, register the artists returned by Matplotlib after assigning
the figure. Use the same orientation as the boxplot:

```python
artists = ax.boxplot([[1, 2, 4], [2, 4, 8]], orientation='horizontal')
chart.figure = fig
chart.plot_widget.register_hover_boxplot(artists, orientation='horizontal')
```

Hovering over a registered box or one of its components shows the category
and median under their axis labels, with quartiles and whisker bounds under
the value axis. Hiding that axis also hides those statistics. The callback
receives the box artist (or median line if the box is disabled) and the box
index.

::: morphui.uix.visualization.plotting
