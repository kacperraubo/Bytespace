import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const setFolderPrivacy = async ({ id, isPublic }) => {
    const url = `/folder/${id}/edit/privacy`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ is_public: isPublic }),
        }),
    );
};

export { setFolderPrivacy };
