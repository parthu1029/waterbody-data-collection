import { useEffect, useState } from "react";
import { GeoJSON, useMap } from "react-leaflet";
import { fetchRegions, deleteRegion } from "../../api/regionApi";
import type { Region } from "../../types/region";

import L from "leaflet";

export default function RegionLayer() {

  const [regions, setRegions] = useState<Region[]>([]);
  const map = useMap();

  useEffect(() => {

    const loadRegions = async () => {

      try {

        const data = await fetchRegions();

        setRegions(data);

        if (data.length > 0) {
          const bounds = L.geoJSON(data.map(r => r.geometry)).getBounds();
          map.fitBounds(bounds);
        }

      } catch (error) {
        console.error("Failed to fetch regions", error);
      }

    };

    loadRegions();

  }, []);

  const handleDelete = async (regionId: string) => {

    const confirmDelete = window.confirm("Delete this region?");

    if (!confirmDelete) return;

    try {

      await deleteRegion(regionId);

      setRegions(prev => prev.filter(r => r.id !== regionId));

    } catch (err) {

      console.error("Delete failed", err);

    }

  };

  return (
    <>
      {regions.map((region) => (

        <GeoJSON
          key={region.id}
          data={region.geometry}
          style={{
            color: "#2563eb",
            weight: 2,
            fillOpacity: 0.2,
          }}
          onEachFeature={(feature, layer) => {

            layer.on({
              click: () => {

                const popupContent = `
                  <div style="display:flex; gap:8px;">
                    <button 
                      id="delete-btn-${region.id}" 
                      style="
                        background:#ef4444;
                        color:white;
                        padding:4px 8px;
                        border-radius:4px;
                        border:none;
                        cursor:pointer;
                      "
                    >
                      Delete
                    </button>
                  </div>
                `;

                layer.bindPopup(popupContent).openPopup();

                // wait for DOM render
                setTimeout(() => {
                  const btn = document.getElementById(`delete-btn-${region.id}`);
                  if (btn) {
                    btn.onclick = () => handleDelete(region.id);
                  }
                }, 0);
              }
            });

          }}
        />

      ))}
    </>
  );
}