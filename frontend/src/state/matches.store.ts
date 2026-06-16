import { BehaviorSubject } from "rxjs";

import {
  predictMatch,
  type MatchPredictionRequest,
  type MatchPredictionResponse,
} from "../api/client";

export interface PredictionState {
  status: "idle" | "loading" | "success" | "error";
  request?: MatchPredictionRequest;
  response?: MatchPredictionResponse;
  error?: string;
}

const initialState: PredictionState = { status: "idle" };

const predictionSubject = new BehaviorSubject<PredictionState>(initialState);

export const predictions$ = predictionSubject.asObservable();

export async function requestPrediction(
  request: MatchPredictionRequest,
): Promise<MatchPredictionResponse> {
  predictionSubject.next({ status: "loading", request });

  try {
    const response = await predictMatch(request);
    predictionSubject.next({ status: "success", request, response });
    return response;
  } catch (error) {
    const message =
      error instanceof Error ? error.message : "Prediction request failed";
    predictionSubject.next({ status: "error", request, error: message });
    throw error;
  }
}
