import { useEffect, useRef } from "react";
import { useMap } from "react-leaflet";
import L from "leaflet";
import "leaflet-draw";

interface Props {
  onRegionDrawn: (geojson: any) => void;
}

export default function RegionDrawer({ onRegionDrawn }: Props) {
  const map = useMap();
  const initialized = useRef(false);

  useEffect(() => {
    if (initialized.current) return;
    initialized.current = true;

    const drawnItems = new L.FeatureGroup();
    map.addLayer(drawnItems);

    const drawControl = new L.Control.Draw({
      draw: {
        rectangle: {
          showArea: false,
          shapeOptions: {
            color: "#3388ff",
          },
        },
        polygon: false,
        polyline: false,
        circle: false,
        marker: false,
        circlemarker: false,
      },
      edit: {
        featureGroup: drawnItems,
      },
    });

    map.addControl(drawControl);

    map.on(L.Draw.Event.CREATED, (event: any) => {
      
      console.log("DRAW EVENT TRIGGERED");

      const layer = event.layer;

      drawnItems.clearLayers();
      drawnItems.addLayer(layer);

      const geojson = layer.toGeoJSON();

      console.log("GeoJSON:", geojson);

      onRegionDrawn(geojson);
    });

  }, [map, onRegionDrawn]);

  return null;
}