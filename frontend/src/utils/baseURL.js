const generateBaseURL = () => {
	const currentHost = window?.location?.host || "localhost:3000";
	const currentProtocol = window?.location?.protocol || "http:";
	const baseURL = `${currentProtocol}//${currentHost.replace(
		"3000",
		"8000",
	)}`;
	return baseURL;
};

export const baseURL = generateBaseURL();
