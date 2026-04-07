import os
from datetime import datetime, timezone, timedelta
from lxml import etree

TCX_NS = "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
EXT_NS = "http://www.garmin.com/xmlschemas/ActivityExtension/v2"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"
TCX_SCHEMA = (
    "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 "
    "http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
)

NSMAP = {
    None: TCX_NS,
    "xsi": XSI_NS,
}


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _add_text_child(parent, tag, data, i, transform=str):
    if data and i < len(data) and data[i] is not None:
        el = etree.SubElement(parent, tag)
        el.text = transform(data[i])
        return el
    return None


def build_tcx(activity: dict, streams: dict, output_path: str) -> str:
    start_time = datetime.fromisoformat(activity["start_date"])
    if start_time.tzinfo is None:
        start_time = start_time.replace(tzinfo=timezone.utc)

    time_data = streams.get("time", [])
    latlng_data = streams.get("latlng")
    alt_data = streams.get("altitude")
    dist_data = streams.get("distance")
    hr_data = streams.get("heartrate")
    watts_data = streams.get("watts")
    cadence_data = streams.get("cadence")

    total_time = time_data[-1] if time_data else 0
    total_dist = dist_data[-1] if dist_data else 0

    root = etree.Element("TrainingCenterDatabase", nsmap=NSMAP)
    root.set(f"{{{XSI_NS}}}schemaLocation", TCX_SCHEMA)

    activities_el = etree.SubElement(root, "Activities")
    activity_el = etree.SubElement(activities_el, "Activity")
    activity_el.set("Sport", "Biking")

    id_el = etree.SubElement(activity_el, "Id")
    id_el.text = _iso(start_time)

    lap_el = etree.SubElement(activity_el, "Lap")
    lap_el.set("StartTime", _iso(start_time))

    total_time_el = etree.SubElement(lap_el, "TotalTimeSeconds")
    total_time_el.text = str(float(total_time))

    dist_el = etree.SubElement(lap_el, "DistanceMeters")
    dist_el.text = str(float(total_dist))

    cal_el = etree.SubElement(lap_el, "Calories")
    cal_el.text = "0"

    intensity_el = etree.SubElement(lap_el, "Intensity")
    intensity_el.text = "Active"

    trigger_el = etree.SubElement(lap_el, "TriggerMethod")
    trigger_el.text = "Manual"

    track_el = etree.SubElement(lap_el, "Track")

    for i in range(len(time_data)):
        tp_el = etree.SubElement(track_el, "Trackpoint")

        tp_time = start_time + timedelta(seconds=time_data[i])
        time_el = etree.SubElement(tp_el, "Time")
        time_el.text = _iso(tp_time)

        if latlng_data and i < len(latlng_data):
            lat, lon = latlng_data[i]
            pos_el = etree.SubElement(tp_el, "Position")
            lat_el = etree.SubElement(pos_el, "LatitudeDegrees")
            lat_el.text = str(lat)
            lon_el = etree.SubElement(pos_el, "LongitudeDegrees")
            lon_el.text = str(lon)

        _add_text_child(tp_el, "AltitudeMeters", alt_data, i)
        _add_text_child(tp_el, "DistanceMeters", dist_data, i)

        if hr_data and i < len(hr_data) and hr_data[i] is not None:
            hr_el = etree.SubElement(tp_el, "HeartRateBpm")
            hr_val_el = etree.SubElement(hr_el, "Value")
            hr_val_el.text = str(int(hr_data[i]))

        _add_text_child(tp_el, "Cadence", cadence_data, i, lambda v: str(int(v)))

        if watts_data and i < len(watts_data) and watts_data[i] is not None:
            ext_el = etree.SubElement(tp_el, "Extensions")
            tpx_el = etree.SubElement(ext_el, f"{{{EXT_NS}}}TPX")
            watts_el = etree.SubElement(tpx_el, f"{{{EXT_NS}}}Watts")
            watts_el.text = str(int(watts_data[i]))

    tree = etree.ElementTree(root)
    tree.write(
        output_path,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
    )
    return output_path
