// More of the stops of events_more.json: s_cells, s_vet, s_cellar, s_table. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

struct FWRStopB : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);
};

void FWRStopB::Intro(const FString& Id)
{
}

void FWRStopB::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
}
