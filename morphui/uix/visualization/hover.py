from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.collections import PathCollection
from matplotlib.container import BarContainer
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedFormatter
from matplotlib.transforms import Bbox


type HoverData = Callable[[Artist, int], Mapping[str, object] | None]


@dataclass(frozen=True)
class HoverTarget:
    artist: Artist
    index: int
    anchor: tuple[float, float]
    xy: tuple[float, float]
    summary_axis: int = 0
    summary: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class HoverBox:
    artist: Artist
    index: int
    median: Line2D
    whiskers: tuple[Line2D, Line2D]
    parts: tuple[Artist, ...]
    horizontal: bool


def hover_boxes(artists: Mapping[str, Sequence[Artist]], horizontal: bool) -> list[HoverBox]:
    boxes = []
    for index, median in enumerate(artists['medians']):
        lower = artists['whiskers'][2 * index]
        upper = artists['whiskers'][2 * index + 1]
        if not (isinstance(median, Line2D) and isinstance(lower, Line2D)
                and isinstance(upper, Line2D)):
            raise TypeError('Expected median and whisker lines returned by Axes.boxplot')
        box = artists['boxes'][index] if artists['boxes'] else median
        parts = (box, median, lower, upper,
                 *artists['caps'][2 * index:2 * index + 2],
                 *artists['means'][index:index + 1],
                 *artists['fliers'][index:index + 1])
        boxes.append(HoverBox(box, index, median, (lower, upper), parts, horizontal))
    return boxes


def nearest_target(
        axes: Axes,
        mouse: tuple[float, float],
        radius: float,
        boxes: Collection[HoverBox] = ()) -> HoverTarget | None:
    """Find a visible data sample or plot element within radius display pixels."""
    best: HoverTarget | None = None
    best_score = (radius ** 2, float('inf'))

    def consider(target: HoverTarget) -> None:
        nonlocal best, best_score
        distance = (target.anchor[0] - mouse[0]) ** 2 + (target.anchor[1] - mouse[1]) ** 2
        score = (distance, -target.artist.get_zorder())
        if score <= best_score:
            best, best_score = target, score

    def nearest_point(points: np.ndarray) -> int | None:
        x, y = points.T
        visible = np.isfinite(points).all(axis=1)
        visible &= (x >= axes.bbox.xmin) & (x <= axes.bbox.xmax)
        visible &= (y >= axes.bbox.ymin) & (y <= axes.bbox.ymax)
        indices = np.flatnonzero(visible)
        if not len(indices):
            return None
        distances = np.sum((points[indices] - mouse) ** 2, axis=1)
        return int(indices[distances.argmin()])

    def nearest_in_bounds(bounds: Bbox) -> tuple[float, float] | None:
        clipped = Bbox.intersection(bounds, axes.bbox)
        if clipped is None or not np.isfinite(clipped.extents).all():
            return None
        x, y = np.clip(mouse, clipped.min, clipped.max)
        return float(x), float(y)

    box_parts = {part for box in boxes for part in box.parts}
    for artist in (*axes.lines, *axes.collections):
        if not artist.get_visible() or artist in box_parts:
            continue
        if isinstance(artist, Line2D) and artist.get_transform().contains_branch(axes.transData):
            data = artist.get_xydata()
            points = artist.get_transform().transform(data)
        elif isinstance(artist, PathCollection):
            data = np.ma.asarray(artist.get_offsets(), dtype=float).filled(np.nan)
            points = artist.get_offset_transform().transform(data)
        else:
            continue
        index = nearest_point(points)
        if index is not None:
            x, y = data[index]
            px, py = points[index]
            consider(HoverTarget(artist, index, (px, py), (x, y)))

    for container in axes.containers:
        if not isinstance(container, BarContainer):
            continue
        for index, bar in enumerate(container.patches):
            if bar.axes is not axes or not bar.get_visible():
                continue
            anchor = nearest_in_bounds(bar.get_window_extent())
            if anchor is None:
                continue
            x, y, width, height = bar.get_bbox().bounds
            xy = (width, y + height / 2) if container.orientation == 'horizontal' else (
                x + width / 2, height)
            consider(HoverTarget(bar, index, anchor, xy))

    for box in boxes:
        if box.median.axes is not axes:
            continue
        value_axis = 0 if box.horizontal else 1
        median = box.median.get_xydata().mean(axis=0)
        lower, upper = box.whiskers
        q1, low = lower.get_xydata()[:, value_axis]
        q3, high = upper.get_xydata()[:, value_axis]
        summary = (('Q1', q1), ('Q3', q3), ('Lower whisker', low), ('Upper whisker', high))
        for part in box.parts:
            if part.axes is not axes or not part.get_visible():
                continue
            if isinstance(part, Line2D) and part.get_linestyle() in ('None', 'none', '', ' '):
                points = part.get_transform().transform(part.get_xydata())
                index = nearest_point(points)
                anchor = (points[index, 0], points[index, 1]) if index is not None else None
            elif isinstance(part, (Line2D, Patch)):
                anchor = nearest_in_bounds(part.get_path().get_extents(part.get_transform()))
            else:
                continue
            if anchor is not None:
                consider(HoverTarget(box.artist, box.index, anchor, (median[0], median[1]),
                                     value_axis, summary))
    return best


def hover_rows(
        axes: Axes,
        target: HoverTarget,
        show_x: bool,
        show_y: bool,
        data: HoverData | None) -> list[tuple[str, object]]:
    rows: list[tuple[str, object]] = []
    for index, (axis, enabled, fallback) in enumerate(
            ((axes.xaxis, show_x, 'x'), (axes.yaxis, show_y, 'y'))):
        if not enabled:
            continue
        formatter = axis.get_major_formatter()
        value = target.xy[index]
        if isinstance(formatter, FixedFormatter):
            ticks = axis.get_majorticklocs()
            tick = np.flatnonzero(ticks == value)
            text = formatter(value, int(tick[0])) if len(tick) else f'{value:g}'
        else:
            text = formatter.format_data_short(value)
        rows.append((axis.get_label_text().strip() or fallback, text))
        if target.summary_axis == index:
            rows.extend((key, formatter.format_data_short(number)) for key, number in target.summary)
    if data is not None:
        extra = data(target.artist, target.index)
        if extra is not None:
            rows.extend(extra.items())
    return rows
