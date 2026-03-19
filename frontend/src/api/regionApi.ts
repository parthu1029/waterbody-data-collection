import apiClient from "./apiClient";

export const fetchRegions = async () => {
  const response = await apiClient.get("/regions");
  return response.data.data;
};

export const createRegion = async (geojson: any) => {

  const response = await apiClient.post("/regions", {
    geometry: geojson.geometry
  });

  return response.data;
};

export const downloadRegionsCSV = async () => {

  const response = await apiClient.get("/regions/export/csv", {
    responseType: "blob"
  })

  return response.data

}

export const deleteRegion = async (regionId: string) => {
  const response = await apiClient.delete(`/regions/${regionId}`)
  return response.data
}