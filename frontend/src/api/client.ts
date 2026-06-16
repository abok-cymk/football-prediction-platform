export interface MatchPredictionRequest {
  home_team: string;
  away_team: string;
  league: string;
  season: string;
  date: string;
  home_odds?: number | null;
  draw_odds?: number | null;
  away_odds?: number | null;
}

export interface MatchPredictionResponse {
  home_win_prob: number;
  draw_prob: number;
  away_win_prob: number;
  model_version: string;
}

export interface HealthResponse {
  status: string;
}

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL ?? "").trim();

async function readJsonResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(
      errorText || `Request failed with status ${response.status}`,
    );
  }

  return response.json() as Promise<T>;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${apiBaseUrl}/health`);
  return readJsonResponse<HealthResponse>(response);
}

export async function predictMatch(
  request: MatchPredictionRequest,
): Promise<MatchPredictionResponse> {
  const response = await fetch(`${apiBaseUrl}/predict`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  return readJsonResponse<MatchPredictionResponse>(response);
}
