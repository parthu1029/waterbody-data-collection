import { useState } from "react";
import { MapContainer, TileLayer, GeoJSON, Popup } from "react-leaflet";

import RegionDrawer from "./RegionDrawer";
import RegionLayer from "./RegionLayer";

import { createRegion, downloadRegionsCSV } from "../../api/regionApi"

export default function MapView() {

  const [pendingRegion, setPendingRegion] = useState<any>(null);
  const [showDownload, setShowDownload] = useState(false)

  const handleRegionDrawn = (geojson: any) => {
    console.log("MAPVIEW RECEIVED GEOJSON");
    setPendingRegion(geojson);
  };

  const handleSaveRegion = async () => {

    if (!pendingRegion) return;

    try {

      const result = await createRegion(pendingRegion);

      console.log("REGION CREATED:", result);

      setPendingRegion(null);

      window.location.reload();

    } catch (error) {

      console.error("CREATE REGION FAILED:", error);

    }

  };

  const handleCancelRegion = () => {
    setPendingRegion(null);
  };


  const handleDownload = async () => {

    try {
      const blob = await downloadRegionsCSV()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement("a")

      a.href = url
      a.download = "regions.csv"

      document.body.appendChild(a)

      a.click()
      a.remove()
      setShowDownload(false)

    } catch (err) {
      console.error("Download failed", err)
    }
  }

  return (

    <div className="relative h-full w-full">

      {/* Map */}
      <MapContainer
        center={[20, 78]}
        zoom={5}
        scrollWheelZoom={true}
        className="h-full w-full"
      >

        <TileLayer
          attribution="© OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {/* Saved regions */}
        <RegionLayer />

        {/* Preview region */}
        {pendingRegion && (
          <GeoJSON
            data={pendingRegion}
            style={{
              color: "#f97316",
              weight: 2,
              fillOpacity: 0.2
            }}
          >
            <Popup closeButton={false}>
              <div className="flex gap-2">

                <button
                  onClick={handleSaveRegion}
                  className="bg-green-500 hover:bg-green-600 text-white px-3 py-1 rounded text-sm"
                >
                  Save
                </button>

                <button
                  onClick={handleCancelRegion}
                  className="bg-red-500 hover:bg-red-600 text-white px-3 py-1 rounded text-sm"
                >
                  Cancel
                </button>

              </div>
            </Popup>
          </GeoJSON>
        )}

        {/* Draw tool */}
        <RegionDrawer onRegionDrawn={handleRegionDrawn} />

      </MapContainer>

      {/* Download Button */}
      <button
        onClick={() => setShowDownload(true)}
        title="Download Regions CSV"
        className="absolute top-4 right-4 bg-white border border-black p-2 rounded shadow z-[1000]"
      >
        <img
          src="/download.png"
          alt="Download"
          className="w-5 h-5"
        />
      </button>

      {/* Confirmation Modal */}
      {showDownload && (

        <div className="absolute inset-0 flex items-center justify-center bg-black/40 z-[1100]">

          <div className="bg-white p-6 rounded-lg shadow-lg">

            <h2 className="text-lg font-semibold mb-4">
              Download region coordinates?
            </h2>

            <div className="flex gap-4">

              <button
                onClick={handleDownload}
                className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded"
              >
                Confirm
              </button>

              <button
                onClick={() => setShowDownload(false)}
                className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded"
              >
                Cancel
              </button>

            </div>

          </div>

        </div>

      )}

    </div>

  )

}