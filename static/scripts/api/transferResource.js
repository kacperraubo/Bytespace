import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const transferResource = async ({ type, id, destinationFolderId }) => {
    const url = `/${type}/${id}/transfer`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ destination_folder_id: destinationFolderId }),
        }),
    );
};

export { transferResource };
